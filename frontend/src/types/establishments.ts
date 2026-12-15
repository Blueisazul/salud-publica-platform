/**
 * Contratos TypeScript estrictos de lista blanca alineados con F4-04
 * (backend/apps/establishments/api_serializers.py y api_queries.py).
 *
 * Nunca tipar ni reenviar campos internos del backend (reviewer_user_id,
 * notes de Review, raw_payload_json, ValidationIssue, etc.).
 */

export const ALLOWED_SECTORS = ["PUBLICO", "PRIVADO", "MIXTO"] as const;
export type SectorType = (typeof ALLOWED_SECTORS)[number];

export const ALLOWED_CATEGORIES = [
  "I-1",
  "I-2",
  "I-3",
  "I-4",
  "II-1",
  "II-2",
  "II-E",
  "III-1",
  "III-2",
  "III-E",
  "SIN_CATEGORIA",
] as const;
export type CategoryCode = (typeof ALLOWED_CATEGORIES)[number];

export const ALLOWED_SORTS = [
  "relevance",
  "name_asc",
  "name_desc",
  "category_asc",
] as const;
export type SortOption = (typeof ALLOWED_SORTS)[number];

export const ALLOWED_CONFIDENCE_STATES = [
  "VERIFICADA_MANUALMENTE",
  "COINCIDENTE_CON_DISTRITO",
  "DECLARADA_EN_PERU",
  "INCONSISTENCIA_TERRITORIAL",
  "CLUSTERING_ANOMALO",
  "COORDENADA_INVALIDA",
  "SIN_COORDENADAS",
] as const;
export type ConfidenceState = (typeof ALLOWED_CONFIDENCE_STATES)[number];

export interface PublicLocation {
  is_mappable: boolean;
  confidence_state: ConfidenceState | string;
  precision_level: string;
  corroboration_result: string;
  lat: number | null;
  lon: number | null;
  warning_message: string | null;
}

export interface PublicProvenance {
  source_code: string;
  source_name: string;
  institution: string;
  license: string;
  source_snapshot_date: string | null;
  captured_at: string | null;
  last_verified_at: string | null;
}

export interface DetailedProvenance extends PublicProvenance {
  official_source_url: string | null;
  attribution_text: string;
  known_limitations: string[];
}

export interface EstablishmentListItem {
  id: string;
  cod_ipress: string;
  name: string;
  category: string;
  institution: string;
  sector: string;
  status: string;
  address: string;
  ubigeo: string;
  department: string;
  province: string;
  district: string;
  location: PublicLocation;
  provenance: PublicProvenance;
}

export interface EstablishmentDetail extends EstablishmentListItem {
  classification: string;
  facility_type: string;
  organization_name: string;
  disa: string;
  red: string;
  microred: string;
  phone: string | null;
  phone_warning: string | null;
  schedule_text: string | null;
  schedule_warning: string | null;
  provenance: DetailedProvenance;
  disclaimer: string;
}

export interface PaginationMeta {
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface EstablishmentListResponse {
  meta: PaginationMeta;
  data: EstablishmentListItem[];
}

export interface EstablishmentDetailResponse {
  data: EstablishmentDetail;
}

export interface GeoJsonFeatureProperties {
  cod_ipress: string;
  name: string;
  category: string;
  sector: string;
  confidence_state: string;
  precision_level: string;
  ubigeo: string;
}

export interface EstablishmentGeoJsonFeature {
  type: "Feature";
  id: string;
  geometry: {
    type: "Point";
    coordinates: [number, number]; // [lon, lat] EPSG:4326
  };
  properties: GeoJsonFeatureProperties;
}

export interface LocationsMeta {
  mapped_count: number;
  total_mapped_matching: number;
  unmapped_matching_count: number;
  limit: number;
  truncated: boolean;
  crs: string;
}

export interface EstablishmentLocationsResponse {
  type: "FeatureCollection";
  meta: LocationsMeta;
  features: EstablishmentGeoJsonFeature[];
}

export interface EstablishmentSearchFilters {
  q?: string;
  department_code?: string;
  province_code?: string;
  ubigeo?: string;
  sector?: SectorType | "";
  organization?: string;
  category?: CategoryCode | "";
  mappable_only?: boolean;
  confidence_state?: string;
  sort?: SortOption;
  page?: number;
  page_size?: number;
}

export interface LocationsQueryFilters {
  bbox?: string;
  ubigeo?: string;
  sector?: SectorType | "";
  category?: CategoryCode | "";
  q?: string;
  limit?: number;
}

export interface ApiProblemFieldError {
  field: string;
  message: string;
}

export interface ApiProblem {
  type: string;
  title: string;
  status: number;
  detail: string;
  errors?: ApiProblemFieldError[];
}

export type ApiErrorKind =
  | "validation"
  | "not_found"
  | "rate_limited"
  | "service_disabled"
  | "server_error"
  | "network"
  | "aborted";

export class SanviaApiError extends Error {
  readonly kind: ApiErrorKind;
  readonly status: number;
  readonly problem: ApiProblem | null;
  readonly retryAfterSeconds: number | null;

  constructor(params: {
    kind: ApiErrorKind;
    status: number;
    message: string;
    problem?: ApiProblem | null;
    retryAfterSeconds?: number | null;
  }) {
    super(params.message);
    this.name = "SanviaApiError";
    this.kind = params.kind;
    this.status = params.status;
    this.problem = params.problem ?? null;
    this.retryAfterSeconds = params.retryAfterSeconds ?? null;
  }
}

/**
 * Defensa en profundidad en cliente: reconstruye únicamente la lista blanca
 * aprobada y garantiza que coordenadas no mapeables siempre queden en null.
 */
export function sanitizeLocation(raw: Partial<PublicLocation> | null | undefined): PublicLocation {
  const isMappable = Boolean(
    raw?.is_mappable &&
      typeof raw?.lat === "number" &&
      Number.isFinite(raw.lat) &&
      typeof raw?.lon === "number" &&
      Number.isFinite(raw.lon) &&
      raw?.confidence_state !== "DECLARADA_EN_PERU",
  );

  return {
    is_mappable: isMappable,
    confidence_state: String(raw?.confidence_state ?? "SIN_COORDENADAS"),
    precision_level: String(raw?.precision_level ?? "NINGUNA"),
    corroboration_result: String(raw?.corroboration_result ?? "NOT_EVALUATED"),
    lat: isMappable ? (raw?.lat as number) : null,
    lon: isMappable ? (raw?.lon as number) : null,
    warning_message: typeof raw?.warning_message === "string" ? raw.warning_message : null,
  };
}

export function sanitizeListItem(raw: Record<string, unknown>): EstablishmentListItem {
  const prov = (raw.provenance ?? {}) as Record<string, unknown>;
  return {
    id: String(raw.id ?? ""),
    cod_ipress: String(raw.cod_ipress ?? ""),
    name: String(raw.name ?? ""),
    category: String(raw.category ?? ""),
    institution: String(raw.institution ?? ""),
    sector: String(raw.sector ?? ""),
    status: String(raw.status ?? ""),
    address: String(raw.address ?? ""),
    ubigeo: String(raw.ubigeo ?? ""),
    department: String(raw.department ?? ""),
    province: String(raw.province ?? ""),
    district: String(raw.district ?? ""),
    location: sanitizeLocation(raw.location as Partial<PublicLocation>),
    provenance: {
      source_code: String(prov.source_code ?? ""),
      source_name: String(prov.source_name ?? ""),
      institution: String(prov.institution ?? ""),
      license: String(prov.license ?? ""),
      source_snapshot_date:
        typeof prov.source_snapshot_date === "string" ? prov.source_snapshot_date : null,
      captured_at: typeof prov.captured_at === "string" ? prov.captured_at : null,
      last_verified_at: typeof prov.last_verified_at === "string" ? prov.last_verified_at : null,
    },
  };
}

export function sanitizeDetail(raw: Record<string, unknown>): EstablishmentDetail {
  const base = sanitizeListItem(raw);
  const prov = (raw.provenance ?? {}) as Record<string, unknown>;
  const limitations = Array.isArray(prov.known_limitations)
    ? prov.known_limitations.map((item) => String(item))
    : [];

  return {
    ...base,
    classification: String(raw.classification ?? ""),
    facility_type: String(raw.facility_type ?? ""),
    organization_name: String(raw.organization_name ?? ""),
    disa: String(raw.disa ?? ""),
    red: String(raw.red ?? ""),
    microred: String(raw.microred ?? ""),
    phone: typeof raw.phone === "string" && raw.phone.trim() ? raw.phone.trim() : null,
    phone_warning: typeof raw.phone_warning === "string" ? raw.phone_warning : null,
    schedule_text:
      typeof raw.schedule_text === "string" && raw.schedule_text.trim()
        ? raw.schedule_text.trim()
        : null,
    schedule_warning: typeof raw.schedule_warning === "string" ? raw.schedule_warning : null,
    provenance: {
      ...base.provenance,
      official_source_url:
        typeof prov.official_source_url === "string" ? prov.official_source_url : null,
      attribution_text: String(prov.attribution_text ?? ""),
      known_limitations: limitations,
    },
    disclaimer: String(raw.disclaimer ?? ""),
  };
}
