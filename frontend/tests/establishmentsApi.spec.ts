import { describe, expect, it, vi } from "vitest";
import {
  EstablishmentsApiClient,
  serializeSearchParams,
} from "../src/services/establishmentsApi";
import { SanviaApiError } from "../src/types/establishments";
import { SYNTHETIC_FIXTURE_LIST_RESPONSE } from "./fixtures/syntheticEstablishments";

function makeJsonResponse(body: unknown, status = 200, headers?: Record<string, string>): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": status >= 400 ? "application/problem+json" : "application/json",
      ...headers,
    },
  });
}

describe("EstablishmentsApiClient", () => {
  it("serializes filters safely and omits empty parameters", () => {
    const params = serializeSearchParams({
      q: "  hospital  ",
      department_code: "15",
      sector: "PUBLICO",
      category: "III-1",
      mappable_only: true,
      sort: "name_asc",
      page: 2,
      page_size: 20,
    });

    expect(params.get("q")).toBe("hospital");
    expect(params.get("department_code")).toBe("15");
    expect(params.get("sector")).toBe("PUBLICO");
    expect(params.get("category")).toBe("III-1");
    expect(params.get("mappable_only")).toBe("true");
    expect(params.get("page")).toBe("2");
    expect(params.has("ubigeo")).toBe(false);
  });

  it("handles HTTP 503 (SANVIA_PUBLIC_CATALOG_ENABLED=False) as service_disabled without retries", async () => {
    const mockFetch = vi.fn().mockResolvedValue(
      makeJsonResponse(
        {
          type: "https://sanvia.pe/problems/catalog-disabled",
          title: "Catalogo publico deshabilitado",
          status: 503,
          detail: "El catalogo publico de establecimientos no esta habilitado.",
        },
        503,
      ),
    );

    const client = new EstablishmentsApiClient({ fetchImpl: mockFetch });
    await expect(client.listEstablishments()).rejects.toMatchObject({
      kind: "service_disabled",
      status: 503,
    });
    expect(mockFetch).toHaveBeenCalledTimes(1);
  });

  it("handles HTTP 429 with Retry-After header and RFC 7807 payload", async () => {
    const mockFetch = vi.fn().mockResolvedValue(
      makeJsonResponse(
        {
          type: "https://sanvia.pe/problems/rate-limited",
          title: "Demasiadas solicitudes",
          status: 429,
          detail: "Limite temporal excedido.",
        },
        429,
        { "Retry-After": "45" },
      ),
    );

    const client = new EstablishmentsApiClient({ fetchImpl: mockFetch });
    try {
      await client.listEstablishments();
      expect.fail("Expected 429 error");
    } catch (err) {
      expect(err).toBeInstanceOf(SanviaApiError);
      const apiErr = err as SanviaApiError;
      expect(apiErr.kind).toBe("rate_limited");
      expect(apiErr.status).toBe(429);
      expect(apiErr.retryAfterSeconds).toBe(45);
    }
  });

  it("handles HTTP 400 validation errors and rejects malformed cod_ipress before network", async () => {
    const mockFetch = vi.fn().mockResolvedValue(
      makeJsonResponse(
        {
          type: "https://sanvia.pe/problems/invalid-parameters",
          title: "Parametros invalidos",
          status: 400,
          detail: "UBIGEO invalido.",
          errors: [{ field: "ubigeo", message: "Debe tener 6 digitos." }],
        },
        400,
      ),
    );

    const client = new EstablishmentsApiClient({ fetchImpl: mockFetch });
    await expect(client.getEstablishmentDetail("123")).rejects.toMatchObject({
      kind: "validation",
      status: 400,
    });
    expect(mockFetch).not.toHaveBeenCalled();

    await expect(client.listEstablishments({ ubigeo: "abc" })).rejects.toMatchObject({
      kind: "validation",
      status: 400,
    });
  });

  it("handles HTTP 404 on detail endpoint", async () => {
    const mockFetch = vi.fn().mockResolvedValue(
      makeJsonResponse(
        {
          type: "https://sanvia.pe/problems/not-found",
          title: "No encontrado",
          status: 404,
          detail: "No existe un establecimiento con COD_IPRESS 99999999.",
        },
        404,
      ),
    );

    const client = new EstablishmentsApiClient({ fetchImpl: mockFetch });
    await expect(client.getEstablishmentDetail("99999999")).rejects.toMatchObject({
      kind: "not_found",
      status: 404,
    });
  });

  it("strips accidental internal backend fields and nullifies non-mappable/DECLARADA_EN_PERU coordinates", async () => {
    const pollutedPayload = {
      meta: SYNTHETIC_FIXTURE_LIST_RESPONSE.meta,
      data: [
        {
          ...SYNTHETIC_FIXTURE_LIST_RESPONSE.data[1],
          reviewer_user_id: 99,
          raw_payload_json: { secret: "internal" },
          review_notes: "nota interna confidencial",
          validation_issues: [{ code: "INTERNAL_FLAG" }],
          location: {
            is_mappable: true, // intenta colar DECLARADA_EN_PERU como mapeable
            confidence_state: "DECLARADA_EN_PERU",
            precision_level: "APROXIMADA",
            corroboration_result: "NO_COVERAGE",
            lat: -12.05,
            lon: -77.04,
            warning_message: "Sin corroboracion",
          },
        },
      ],
    };

    const mockFetch = vi.fn().mockResolvedValue(makeJsonResponse(pollutedPayload, 200));
    const client = new EstablishmentsApiClient({ fetchImpl: mockFetch });
    const res = await client.listEstablishments();

    const item = res.data[0] as unknown as Record<string, unknown>;
    expect(item.reviewer_user_id).toBeUndefined();
    expect(item.raw_payload_json).toBeUndefined();
    expect(item.review_notes).toBeUndefined();
    expect(item.validation_issues).toBeUndefined();
    expect(res.data[0].location.is_mappable).toBe(false);
    expect(res.data[0].location.lat).toBeNull();
    expect(res.data[0].location.lon).toBeNull();
  });

  it("deduplicates identical concurrent in-flight requests", async () => {
    let resolveFetch!: (value: Response) => void;
    const mockFetch = vi.fn(
      () =>
        new Promise<Response>((resolve) => {
          resolveFetch = resolve;
        }),
    );

    const client = new EstablishmentsApiClient({ fetchImpl: mockFetch });
    const p1 = client.listEstablishments({ q: "lima" });
    const p2 = client.listEstablishments({ q: "lima" });

    resolveFetch(makeJsonResponse(SYNTHETIC_FIXTURE_LIST_RESPONSE, 200));
    const [r1, r2] = await Promise.all([p1, p2]);

    expect(mockFetch).toHaveBeenCalledTimes(1);
    expect(r1.meta.total).toBe(2);
    expect(r2.meta.total).toBe(2);
  });
});
