/**
 * Cliente HTTP centralizado y tipado para la API REST v1 de establecimientos (F4-04).
 *
 * Reglas de diseno:
 * - Rutas relativas bajo `/api/v1/` (sin CORS abierto; proxy local en Vite).
 * - Cancelacion de solicitudes obsoletas via AbortController.
 * - Deduplicacion de solicitudes identicas en vuelo y cero ciclos de reintentos.
 * - Manejo explicito de RFC 7807 (`application/problem+json`), HTTP 400, 404, 429
 *   (con `Retry-After`) y 503 (`SANVIA_PUBLIC_CATALOG_ENABLED = False`).
 * - Defensa en profundidad mediante reconstruccion de lista blanca en cliente.
 */

import {
  type ApiErrorKind,
  type ApiProblem,
  type EstablishmentDetailResponse,
  type EstablishmentGeoJsonFeature,
  type EstablishmentListResponse,
  type EstablishmentLocationsResponse,
  type EstablishmentSearchFilters,
  type LocationsQueryFilters,
  SanviaApiError,
  sanitizeDetail,
  sanitizeListItem,
} from "../types/establishments";

const DEFAULT_API_BASE = "/api/v1";
const COD_IPRESS_PATTERN = /^\d{8}$/;

function resolveApiBase(): string {
  const configured = (import.meta.env?.VITE_API_BASE_URL as string | undefined)?.trim();
  if (!configured) {
    return DEFAULT_API_BASE;
  }
  return configured.replace(/\/+$/, "");
}

export function serializeSearchParams(filters: EstablishmentSearchFilters): URLSearchParams {
  const params = new URLSearchParams();
  const q = filters.q?.trim();
  if (q) params.set("q", q.slice(0, 120));
  if (filters.department_code?.trim()) params.set("department_code", filters.department_code.trim());
  if (filters.province_code?.trim()) params.set("province_code", filters.province_code.trim());
  if (filters.ubigeo?.trim()) params.set("ubigeo", filters.ubigeo.trim());
  if (filters.sector?.trim()) params.set("sector", filters.sector.trim());
  if (filters.organization?.trim()) params.set("organization", filters.organization.trim().slice(0, 120));
  if (filters.category?.trim()) params.set("category", filters.category.trim());
  if (filters.mappable_only) params.set("mappable_only", "true");
  if (filters.confidence_state?.trim()) params.set("confidence_state", filters.confidence_state.trim());
  if (filters.sort) params.set("sort", filters.sort);
  if (filters.page && filters.page > 0) params.set("page", String(filters.page));
  if (filters.page_size && filters.page_size > 0) params.set("page_size", String(filters.page_size));
  return params;
}

export function serializeLocationsParams(filters: LocationsQueryFilters): URLSearchParams {
  const params = new URLSearchParams();
  if (filters.bbox?.trim()) params.set("bbox", filters.bbox.trim());
  if (filters.ubigeo?.trim()) params.set("ubigeo", filters.ubigeo.trim());
  if (filters.sector?.trim()) params.set("sector", filters.sector.trim());
  if (filters.category?.trim()) params.set("category", filters.category.trim());
  if (filters.q?.trim()) params.set("q", filters.q.trim().slice(0, 120));
  if (filters.limit && filters.limit > 0) params.set("limit", String(filters.limit));
  return params;
}

function classifyHttpError(status: number): ApiErrorKind {
  if (status === 400) return "validation";
  if (status === 404) return "not_found";
  if (status === 429) return "rate_limited";
  if (status === 503) return "service_disabled";
  return "server_error";
}

function parseRetryAfter(headerValue: string | null): number | null {
  if (!headerValue) return null;
  const parsed = Number.parseInt(headerValue.trim(), 10);
  return Number.isFinite(parsed) && parsed > 0 ? parsed : null;
}

async function parseProblemPayload(response: Response): Promise<ApiProblem | null> {
  try {
    const body = (await response.json()) as Record<string, unknown>;
    if (body && typeof body === "object" && typeof body.title === "string") {
      return {
        type: String(body.type ?? "about:blank"),
        title: String(body.title),
        status: typeof body.status === "number" ? body.status : response.status,
        detail: String(body.detail ?? ""),
        errors: Array.isArray(body.errors)
          ? body.errors.map((e) => ({
              field: String((e as Record<string, unknown>).field ?? ""),
              message: String((e as Record<string, unknown>).message ?? ""),
            }))
          : undefined,
      };
    }
  } catch {
    return null;
  }
  return null;
}

export class EstablishmentsApiClient {
  private readonly baseUrl: string;
  private readonly fetchImpl: typeof fetch;
  private readonly inFlight = new Map<string, Promise<unknown>>();

  constructor(options?: { baseUrl?: string; fetchImpl?: typeof fetch }) {
    this.baseUrl = (options?.baseUrl ?? resolveApiBase()).replace(/\/+$/, "");
    this.fetchImpl = options?.fetchImpl ?? ((...args) => fetch(...args));
  }

  private async requestJson<T>(url: string, signal?: AbortSignal): Promise<T> {
    if (!signal && this.inFlight.has(url)) {
      return this.inFlight.get(url) as Promise<T>;
    }

    const promise = (async () => {
      let response: Response;
      try {
        response = await this.fetchImpl(url, {
          method: "GET",
          headers: {
            Accept: "application/json, application/problem+json",
          },
          signal,
        });
      } catch (err) {
        if (err instanceof DOMException && err.name === "AbortError") {
          throw new SanviaApiError({
            kind: "aborted",
            status: 0,
            message: "Solicitud cancelada por una consulta más reciente.",
          });
        }
        throw new SanviaApiError({
          kind: "network",
          status: 0,
          message:
            "No fue posible conectar con el servicio de consulta de establecimientos. Verifica tu conexión e inténtalo nuevamente.",
        });
      }

      if (!response.ok) {
        const problem = await parseProblemPayload(response);
        const kind = classifyHttpError(response.status);
        const retryAfterSeconds =
          response.status === 429 ? parseRetryAfter(response.headers.get("Retry-After")) : null;

        const defaultMessages: Record<ApiErrorKind, string> = {
          validation: "Uno o más filtros ingresados no tienen el formato válido.",
          not_found: "No se encontró el establecimiento solicitado.",
          rate_limited:
            retryAfterSeconds !== null
              ? `Se superó el límite temporal de consultas. Espera ${retryAfterSeconds} segundos antes de intentar nuevamente.`
              : "Se superó el límite temporal de consultas. Espera unos segundos antes de intentar nuevamente.",
          service_disabled:
            "El catálogo público de establecimientos se encuentra temporalmente deshabilitado mientras concluye el proceso de revisión y autorización.",
          server_error: "Ocurrió un error interno al procesar la consulta.",
          network: "No se pudo conectar con el servicio.",
          aborted: "Solicitud cancelada.",
        };

        throw new SanviaApiError({
          kind,
          status: response.status,
          message: problem?.detail || defaultMessages[kind],
          problem,
          retryAfterSeconds,
        });
      }

      return (await response.json()) as T;
    })();

    if (!signal) {
      this.inFlight.set(url, promise);
      promise
        .finally(() => {
          this.inFlight.delete(url);
        })
        .catch(() => {
          // El llamador recibe el rechazo original de `promise`; evitamos un segundo rechazo no capturado.
        });
    }

    return promise;
  }

  async listEstablishments(
    filters: EstablishmentSearchFilters = {},
    signal?: AbortSignal,
  ): Promise<EstablishmentListResponse> {
    const params = serializeSearchParams(filters);
    const qs = params.toString();
    const url = `${this.baseUrl}/establishments${qs ? `?${qs}` : ""}`;
    const raw = await this.requestJson<Record<string, unknown>>(url, signal);

    const rawMeta = (raw.meta ?? {}) as Record<string, unknown>;
    const rawData = Array.isArray(raw.data) ? raw.data : [];

    return {
      meta: {
        total: Number(rawMeta.total ?? 0),
        page: Number(rawMeta.page ?? 1),
        page_size: Number(rawMeta.page_size ?? 20),
        total_pages: Number(rawMeta.total_pages ?? 0),
      },
      data: rawData.map((entry) => sanitizeListItem((entry ?? {}) as Record<string, unknown>)),
    };
  }

  async getEstablishmentDetail(
    codIpress: string,
    signal?: AbortSignal,
  ): Promise<EstablishmentDetailResponse> {
    const clean = codIpress.trim();
    if (!COD_IPRESS_PATTERN.test(clean)) {
      throw new SanviaApiError({
        kind: "validation",
        status: 400,
        message: "El código IPRESS debe tener exactamente 8 dígitos numéricos (incluyendo ceros iniciales).",
        problem: {
          type: "https://sanvia.pe/problems/invalid-parameters",
          title: "Parámetros de consulta inválidos",
          status: 400,
          detail: "cod_ipress debe tener exactamente 8 dígitos numéricos.",
          errors: [{ field: "cod_ipress", message: "Debe tener exactamente 8 dígitos numéricos." }],
        },
      });
    }

    const url = `${this.baseUrl}/establishments/${encodeURIComponent(clean)}`;
    const raw = await this.requestJson<Record<string, unknown>>(url, signal);
    const data = (raw.data ?? {}) as Record<string, unknown>;
    return {
      data: sanitizeDetail(data),
    };
  }

  async listLocations(
    filters: LocationsQueryFilters = {},
    signal?: AbortSignal,
  ): Promise<EstablishmentLocationsResponse> {
    const params = serializeLocationsParams(filters);
    const qs = params.toString();
    const url = `${this.baseUrl}/establishments/locations${qs ? `?${qs}` : ""}`;
    const raw = await this.requestJson<Record<string, unknown>>(url, signal);

    const rawMeta = (raw.meta ?? {}) as Record<string, unknown>;
    const rawFeatures = Array.isArray(raw.features) ? raw.features : [];

    const features: EstablishmentGeoJsonFeature[] = [];
    for (const item of rawFeatures) {
      const f = (item ?? {}) as Record<string, unknown>;
      const geom = (f.geometry ?? {}) as Record<string, unknown>;
      const coords = Array.isArray(geom.coordinates) ? geom.coordinates : [];
      const props = (f.properties ?? {}) as Record<string, unknown>;
      if (
        geom.type !== "Point" ||
        coords.length !== 2 ||
        typeof coords[0] !== "number" ||
        typeof coords[1] !== "number" ||
        !Number.isFinite(coords[0]) ||
        !Number.isFinite(coords[1]) ||
        props.confidence_state === "DECLARADA_EN_PERU"
      ) {
        continue;
      }
      features.push({
        type: "Feature",
        id: String(f.id ?? ""),
        geometry: {
          type: "Point",
          coordinates: [coords[0], coords[1]],
        },
        properties: {
          cod_ipress: String(props.cod_ipress ?? ""),
          name: String(props.name ?? ""),
          category: String(props.category ?? ""),
          sector: String(props.sector ?? ""),
          confidence_state: String(props.confidence_state ?? ""),
          precision_level: String(props.precision_level ?? ""),
          ubigeo: String(props.ubigeo ?? ""),
        },
      });
    }

    return {
      type: "FeatureCollection",
      meta: {
        mapped_count: Number(rawMeta.mapped_count ?? features.length),
        total_mapped_matching: Number(rawMeta.total_mapped_matching ?? features.length),
        unmapped_matching_count: Number(rawMeta.unmapped_matching_count ?? 0),
        limit: Number(rawMeta.limit ?? 500),
        truncated: Boolean(rawMeta.truncated ?? false),
        crs: String(rawMeta.crs ?? "EPSG:4326"),
      },
      features,
    };
  }
}

export const defaultEstablishmentsApi = new EstablishmentsApiClient();
