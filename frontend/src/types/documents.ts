/**
 * Contratos TypeScript estrictos de lista blanca para la biblioteca normativa (F5).
 * Alineados con backend/apps/documents/api_serializers.py y ADR-11 Opcion 1.
 */

export const ALLOWED_DOCUMENT_TYPES = [
  "LEY",
  "DS",
  "DL",
  "RM",
  "RD",
  "DIRECTIVA",
  "NTS",
  "GUIA",
] as const;
export type DocumentType = (typeof ALLOWED_DOCUMENT_TYPES)[number];

export const ALLOWED_VALIDITY_STATUSES = [
  "VIGENTE",
  "MODIFICADA",
  "DEROGADA",
  "NO_VERIFICADA",
] as const;
export type ValidityStatus = (typeof ALLOWED_VALIDITY_STATUSES)[number];

export const ALLOWED_DOCUMENT_SORTS = [
  "relevance",
  "published_desc",
  "published_asc",
] as const;
export type DocumentSortOption = (typeof ALLOWED_DOCUMENT_SORTS)[number];

export interface DocumentListItem {
  id: number;
  norm_number: string;
  title: string;
  document_type: string;
  institution: string;
  subjects: string[];
  published_at: string | null;
  effective_from: string | null;
  validity_status: string;
  publication_status: string;
  superseded_by_document_id: number | null;
  superseded_warning: string | null;
  requires_noindex: boolean;
  last_reviewed_at: string | null;
  official_url: string | null;
  pdf_url: string | null;
  disclaimer_code: string;
}

export interface DocumentVersionPublic {
  version_label: string;
  captured_at: string | null;
  extraction_method: string;
  file_sha256: string | null;
  summary_plain_language: string | null;
}

export interface DocumentOfficialSource {
  official_url: string;
  pdf_url: string | null;
  is_primary_official: boolean;
  redistribution_policy: string;
  last_http_status: number | null;
  last_checked_at: string | null;
}

export interface DocumentRelationshipItem {
  relation_type: string;
  document_id: number;
  norm_number: string;
  title: string;
  validity_status: string;
  effective_date: string | null;
  verified: boolean;
}

export interface DocumentDetail extends DocumentListItem {
  organization_name: string;
  version: DocumentVersionPublic | null;
  versions: DocumentVersionPublic[];
  official_sources: DocumentOfficialSource[];
  relationships: {
    outgoing: DocumentRelationshipItem[];
    incoming: DocumentRelationshipItem[];
  };
  provenance: {
    source_code: string;
    source_name: string;
    institution: string;
    redistribution_policy: string;
    captured_at: string | null;
    last_reviewed_at: string | null;
  };
  disclaimer: string;
}

export interface DocumentListResponse {
  meta: {
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
    include_superseded: boolean;
  };
  data: DocumentListItem[];
}

export interface DocumentDetailResponse {
  data: DocumentDetail;
}

export interface DocumentSearchFilters {
  q?: string;
  institution?: string;
  document_type?: DocumentType | "";
  subject?: string;
  validity_status?: ValidityStatus | "";
  published_from?: string;
  published_to?: string;
  include_superseded?: boolean;
  sort?: DocumentSortOption;
  page?: number;
  page_size?: number;
}

export function sanitizeDocumentListItem(raw: Record<string, unknown>): DocumentListItem {
  const pubStatus = String(raw.publication_status ?? "");
  const supersededWarning =
    typeof raw.superseded_warning === "string"
      ? raw.superseded_warning
      : pubStatus === "SUSTITUIDO"
        ? "DOCUMENTO SUSTITUIDO — NO VIGENTE"
        : null;

  return {
    id: Number(raw.id ?? 0),
    norm_number: String(raw.norm_number ?? ""),
    title: String(raw.title ?? ""),
    document_type: String(raw.document_type ?? ""),
    institution: String(raw.institution ?? ""),
    subjects: Array.isArray(raw.subjects) ? raw.subjects.map((s) => String(s)) : [],
    published_at: typeof raw.published_at === "string" ? raw.published_at : null,
    effective_from: typeof raw.effective_from === "string" ? raw.effective_from : null,
    validity_status: String(raw.validity_status ?? "NO_VERIFICADA"),
    publication_status: pubStatus,
    superseded_by_document_id:
      typeof raw.superseded_by_document_id === "number" ? raw.superseded_by_document_id : null,
    superseded_warning: supersededWarning,
    requires_noindex: Boolean(raw.requires_noindex ?? pubStatus !== "PUBLICADO"),
    last_reviewed_at: typeof raw.last_reviewed_at === "string" ? raw.last_reviewed_at : null,
    official_url: typeof raw.official_url === "string" && raw.official_url ? raw.official_url : null,
    pdf_url: typeof raw.pdf_url === "string" && raw.pdf_url ? raw.pdf_url : null,
    disclaimer_code: String(raw.disclaimer_code ?? ""),
  };
}

export function sanitizeDocumentDetail(raw: Record<string, unknown>): DocumentDetail {
  const base = sanitizeDocumentListItem(raw);
  const ver = (raw.version ?? null) as Record<string, unknown> | null;
  const sources = Array.isArray(raw.official_sources) ? raw.official_sources : [];
  const rels = (raw.relationships ?? {}) as Record<string, unknown>;
  const prov = (raw.provenance ?? {}) as Record<string, unknown>;

  const mapRel = (entry: unknown): DocumentRelationshipItem => {
    const r = (entry ?? {}) as Record<string, unknown>;
    return {
      relation_type: String(r.relation_type ?? ""),
      document_id: Number(r.document_id ?? 0),
      norm_number: String(r.norm_number ?? ""),
      title: String(r.title ?? ""),
      validity_status: String(r.validity_status ?? "NO_VERIFICADA"),
      effective_date: typeof r.effective_date === "string" ? r.effective_date : null,
      verified: Boolean(r.verified),
    };
  };

  const mapVersion = (v: Record<string, unknown>): DocumentVersionPublic => ({
    version_label: String(v.version_label ?? ""),
    captured_at: typeof v.captured_at === "string" ? v.captured_at : null,
    extraction_method: String(v.extraction_method ?? ""),
    file_sha256: typeof v.file_sha256 === "string" ? v.file_sha256 : null,
    summary_plain_language:
      typeof v.summary_plain_language === "string" ? v.summary_plain_language : null,
  });

  const rawVersions = Array.isArray(raw.versions)
    ? raw.versions.map((entry) => mapVersion((entry ?? {}) as Record<string, unknown>))
    : ver
      ? [mapVersion(ver)]
      : [];

  return {
    ...base,
    organization_name: String(raw.organization_name ?? ""),
    version: ver ? mapVersion(ver) : null,
    versions: rawVersions,
    official_sources: sources.map((entry) => {
      const s = (entry ?? {}) as Record<string, unknown>;
      return {
        official_url: String(s.official_url ?? ""),
        pdf_url: typeof s.pdf_url === "string" && s.pdf_url ? s.pdf_url : null,
        is_primary_official: Boolean(s.is_primary_official),
        redistribution_policy: String(s.redistribution_policy ?? "METADATA_AND_LINK"),
        last_http_status: typeof s.last_http_status === "number" ? s.last_http_status : null,
        last_checked_at: typeof s.last_checked_at === "string" ? s.last_checked_at : null,
      };
    }),
    relationships: {
      outgoing: Array.isArray(rels.outgoing) ? rels.outgoing.map(mapRel) : [],
      incoming: Array.isArray(rels.incoming) ? rels.incoming.map(mapRel) : [],
    },
    provenance: {
      source_code: String(prov.source_code ?? ""),
      source_name: String(prov.source_name ?? ""),
      institution: String(prov.institution ?? ""),
      redistribution_policy: String(prov.redistribution_policy ?? "METADATA_AND_LINK"),
      captured_at: typeof prov.captured_at === "string" ? prov.captured_at : null,
      last_reviewed_at: typeof prov.last_reviewed_at === "string" ? prov.last_reviewed_at : null,
    },
    disclaimer: String(raw.disclaimer ?? ""),
  };
}
