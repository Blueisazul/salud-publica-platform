/**
 * Cliente HTTP tipado para la API REST v1 de biblioteca normativa (/api/v1/documents*).
 * Reutiliza el mismo modelo de errores RFC 7807 (SanviaApiError) y proteccion de lista blanca.
 */

import {
  type DocumentDetailResponse,
  type DocumentListResponse,
  type DocumentSearchFilters,
  sanitizeDocumentDetail,
  sanitizeDocumentListItem,
} from "../types/documents";
import { type ApiErrorKind, type ApiProblem, SanviaApiError } from "../types/establishments";

const DEFAULT_API_BASE = "/api/v1";

function resolveApiBase(): string {
  const configured = (import.meta.env?.VITE_API_BASE_URL as string | undefined)?.trim();
  return configured ? configured.replace(/\/+$/, "") : DEFAULT_API_BASE;
}

export function serializeDocumentSearchParams(filters: DocumentSearchFilters): URLSearchParams {
  const params = new URLSearchParams();
  if (filters.q?.trim()) params.set("q", filters.q.trim().slice(0, 150));
  if (filters.institution?.trim()) params.set("institution", filters.institution.trim().slice(0, 150));
  if (filters.document_type?.trim()) params.set("document_type", filters.document_type.trim());
  if (filters.subject?.trim()) params.set("subject", filters.subject.trim().slice(0, 80));
  if (filters.validity_status?.trim()) params.set("validity_status", filters.validity_status.trim());
  if (filters.published_from?.trim()) params.set("published_from", filters.published_from.trim());
  if (filters.published_to?.trim()) params.set("published_to", filters.published_to.trim());
  if (filters.include_superseded) params.set("include_superseded", "true");
  if (filters.sort) params.set("sort", filters.sort);
  if (filters.page && filters.page > 0) params.set("page", String(filters.page));
  if (filters.page_size && filters.page_size > 0) params.set("page_size", String(filters.page_size));
  return params;
}

function classifyHttpError(status: number): ApiErrorKind {
  if (status === 400) return "validation";
  if (status === 404) return "not_found";
  if (status === 429) return "rate_limited";
  if (status === 503) return "service_disabled";
  return "server_error";
}

async function parseProblem(response: Response): Promise<ApiProblem | null> {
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

export class DocumentsApiClient {
  private readonly baseUrl: string;
  private readonly fetchImpl: typeof fetch;

  constructor(options?: { baseUrl?: string; fetchImpl?: typeof fetch }) {
    this.baseUrl = (options?.baseUrl ?? resolveApiBase()).replace(/\/+$/, "");
    this.fetchImpl = options?.fetchImpl ?? ((...args) => fetch(...args));
  }

  private async requestJson<T>(url: string, signal?: AbortSignal): Promise<T> {
    let response: Response;
    try {
      response = await this.fetchImpl(url, {
        method: "GET",
        headers: { Accept: "application/json, application/problem+json" },
        signal,
      });
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        throw new SanviaApiError({
          kind: "aborted",
          status: 0,
          message: "Solicitud documental cancelada por una consulta más reciente.",
        });
      }
      throw new SanviaApiError({
        kind: "network",
        status: 0,
        message: "No fue posible conectar con el servicio de biblioteca normativa.",
      });
    }

    if (!response.ok) {
      const problem = await parseProblem(response);
      const kind = classifyHttpError(response.status);
      const retryRaw = response.headers.get("Retry-After");
      const retryAfterSeconds =
        response.status === 429 && retryRaw ? Number.parseInt(retryRaw, 10) || null : null;

      const defaults: Record<ApiErrorKind, string> = {
        validation: "Uno o más filtros documentales no son válidos.",
        not_found: "No se encontró el documento normativo solicitado.",
        rate_limited: "Se superó el límite temporal de consultas. Intenta nuevamente en unos segundos.",
        service_disabled:
          "La biblioteca documental pública se encuentra temporalmente deshabilitada mientras concluye la revisión y autorización.",
        server_error: "Ocurrió un error interno al consultar la biblioteca documental.",
        network: "No se pudo conectar con el servicio.",
        aborted: "Solicitud cancelada.",
      };

      throw new SanviaApiError({
        kind,
        status: response.status,
        message: problem?.detail || defaults[kind],
        problem,
        retryAfterSeconds,
      });
    }

    return (await response.json()) as T;
  }

  async listDocuments(
    filters: DocumentSearchFilters = {},
    signal?: AbortSignal,
  ): Promise<DocumentListResponse> {
    const qs = serializeDocumentSearchParams(filters).toString();
    const url = `${this.baseUrl}/documents${qs ? `?${qs}` : ""}`;
    const raw = await this.requestJson<Record<string, unknown>>(url, signal);
    const meta = (raw.meta ?? {}) as Record<string, unknown>;
    const data = Array.isArray(raw.data) ? raw.data : [];

    return {
      meta: {
        total: Number(meta.total ?? 0),
        page: Number(meta.page ?? 1),
        page_size: Number(meta.page_size ?? 20),
        total_pages: Number(meta.total_pages ?? 0),
        include_superseded: Boolean(meta.include_superseded ?? false),
      },
      data: data.map((entry) => sanitizeDocumentListItem((entry ?? {}) as Record<string, unknown>)),
    };
  }

  async getDocumentDetail(id: string | number, signal?: AbortSignal): Promise<DocumentDetailResponse> {
    const clean = String(id).trim();
    if (!/^\d+$/.test(clean) || Number.parseInt(clean, 10) <= 0) {
      throw new SanviaApiError({
        kind: "validation",
        status: 400,
        message: "El identificador del documento debe ser un número entero positivo.",
      });
    }
    const url = `${this.baseUrl}/documents/${encodeURIComponent(clean)}`;
    const raw = await this.requestJson<Record<string, unknown>>(url, signal);
    return {
      data: sanitizeDocumentDetail((raw.data ?? {}) as Record<string, unknown>),
    };
  }
}

export const defaultDocumentsApi = new DocumentsApiClient();
