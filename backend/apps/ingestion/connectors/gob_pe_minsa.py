"""Conector controlado SRC-04 — Gob.pe / MINSA Normas Legales (solo metadatos y enlaces).

Cumple ADR-06, ADR-09, ADR-11, legal-research.md y robots.txt de www.gob.pe:
- Implementa el contrato comun SourceConnector sin modificar la interfaz contractual.
- Reutiliza PoliteHttpClient (HTTPS estricto, dominio autorizado www.gob.pe,
  robots.txt, retardo >= 5 s obligatorio en gob.pe, concurrencia 1/dominio,
  reintentos acotados, ETag/Last-Modified/HTTP 304).
- Prohibe expresamente consultar parametros ?sheet= o &sheet= (bloqueados por
  www.gob.pe/robots.txt) y NO descarga ni redistribuye archivos PDF de cdn.www.gob.pe.
- Opera exclusivamente en modo METADATA_AND_LINK (Art. 9.b D.L. N.° 822): registra
  metadatos factuales y enlaces oficiales sin interpretar normas ni inferir vigencia
  (validity_status=NO_VERIFICADA, publication_status=NO_PUBLICADO, approval_status=PENDING).
"""

from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlencode, urljoin, urlparse

from bs4 import BeautifulSoup
from pydantic import ValidationError as PydanticValidationError

from apps.validation.schemas import GobPeMinsaNormRow

from .base import (
    CollectedArtifact,
    ConnectorIssue,
    ResourceMetadata,
    RunReport,
    SourceConnector,
    StagingRecord,
    ValidationResult,
    compute_sha256,
)
from .http_client import PoliteHttpClient, RobotsDisallowedError

GOB_PE_SOURCE_CODE = "SRC-04"
GOB_PE_INSTITUTION = "Ministerio de Salud (MINSA)"
GOB_PE_BASE_URL = "https://www.gob.pe"
GOB_PE_MINSA_NORMAS_URL = "https://www.gob.pe/institucion/minsa/normas-legales"
GOB_PE_ALLOWED_DOMAINS = ("www.gob.pe",)
GOB_PE_DEFAULT_USER_AGENT = "SANVIA/0.1"
GOB_PE_NORM_PATH_RE = re.compile(r"^/institucion/minsa/normas-legales/(\d+)-[^/?#]+$")


def build_gobpe_minsa_normas_url(
    *,
    base_url: str = GOB_PE_MINSA_NORMAS_URL,
    start_date: str = "",
    end_date: str = "",
    norm_type_id: str = "",
) -> str:
    """Construye la URL oficial filtrada de primera pagina (sin parametro sheet=)."""
    parsed = urlparse(base_url)
    query_params = parse_qs(parsed.query, keep_blank_values=True)
    if "sheet" in {k.lower() for k in query_params}:
        raise RobotsDisallowedError(
            "Parametro 'sheet' prohibido por www.gob.pe/robots.txt (Disallow: /*?sheet= y /*&sheet=)."
        )

    params: list[tuple[str, str]] = []
    if start_date.strip():
        params.append(("filter[start_date]", start_date.strip()))
    if end_date.strip():
        params.append(("filter[end_date]", end_date.strip()))
    if norm_type_id.strip():
        params.append(("filter[type]", norm_type_id.strip()))

    if not params:
        return base_url
    sep = "&" if parsed.query else "?"
    return f"{base_url}{sep}{urlencode(params)}"


def assert_url_respects_gobpe_robots_rules(url: str) -> None:
    """Verifica guardas locales de robots.txt de gob.pe antes de emitir solicitudes."""
    parsed = urlparse(url)
    if parsed.path.startswith("/admin/"):
        raise RobotsDisallowedError(f"Ruta /admin/ prohibida por www.gob.pe/robots.txt: {url}")
    query_keys = {k.lower() for k in parse_qs(parsed.query, keep_blank_values=True)}
    if "sheet" in query_keys or "?sheet=" in url.lower() or "&sheet=" in url.lower():
        raise RobotsDisallowedError(
            f"Paginacion 'sheet=' prohibida por www.gob.pe/robots.txt: {url}"
        )


def _extract_cards_from_html_text(
    html_text: str,
) -> tuple[list[dict[str, str]], list[ConnectorIssue], int]:
    """Extrae tarjetas de normas MINSA desde HTML UTF-8 (reutilizado por hash y parseo)."""
    soup = BeautifulSoup(html_text, "html.parser")
    seen_cards: list[Any] = []
    for anchor in soup.find_all("a", href=True):
        href = str(anchor.get("href", "")).strip()
        if not GOB_PE_NORM_PATH_RE.match(urlparse(href).path):
            continue
        if anchor.get_text(" ", strip=True).lower() == "leer más":
            continue
        card = anchor.find_parent("li") or anchor.find_parent("article") or anchor.find_parent("div")
        if card is not None and card not in seen_cards:
            seen_cards.append(card)

    extracted: list[dict[str, str]] = []
    parse_issues: list[ConnectorIssue] = []
    for idx, card in enumerate(seen_cards, start=1):
        title_anchor = None
        for cand in card.find_all("a", href=True):
            cand_href = str(cand.get("href", "")).strip()
            if GOB_PE_NORM_PATH_RE.match(urlparse(cand_href).path):
                if cand.get_text(" ", strip=True).lower() != "leer más":
                    title_anchor = cand
                    break
        if title_anchor is None:
            parse_issues.append(
                ConnectorIssue(
                    entity_type="Document",
                    entity_id=f"card-{idx}",
                    issue_code="MALFORMED_HTML_CARD",
                    severity="ALTA",
                    description=f"Tarjeta {idx} sin enlace de titulo valido a norma MINSA.",
                    is_blocking_error=True,
                )
            )
            continue

        raw_href = str(title_anchor.get("href", "")).strip()
        match = GOB_PE_NORM_PATH_RE.match(urlparse(raw_href).path)
        assert match is not None
        numeric_id = match.group(1)
        official_url = urljoin(GOB_PE_BASE_URL, raw_href)
        title_raw = title_anchor.get_text(" ", strip=True)

        summary_raw = ""
        h3 = title_anchor.find_parent("h3")
        if h3 and h3.get("aria-describedby"):
            desc_node = card.find(id=h3.get("aria-describedby"))
            if desc_node is not None:
                summary_raw = desc_node.get_text(" ", strip=True)

        pdf_url = ""
        pdf_anchor = card.find(
            "a",
            href=lambda h: bool(h)
            and ("cdn.www.gob.pe" in str(h).lower() or str(h).lower().endswith(".pdf")),
        )
        if pdf_anchor is not None:
            pdf_url = urljoin(GOB_PE_BASE_URL, str(pdf_anchor.get("href", "")).strip())

        time_node = card.find("time")
        published_at_raw = ""
        if time_node is not None:
            published_at_raw = str(
                time_node.get("datetime") or time_node.get_text(" ", strip=True)
            ).strip()

        extracted.append(
            {
                "gobpe_numeric_id": numeric_id,
                "external_record_id": f"gobpe-minsa-{numeric_id}",
                "title_raw": title_raw,
                "official_url": official_url,
                "pdf_url": pdf_url,
                "published_at_raw": published_at_raw,
                "summary_excerpt_raw": summary_raw,
            }
        )
    return extracted, parse_issues, len(seen_cards)


def _compute_canonical_listing_sha256(raw_bytes: bytes, fallback_sha256: str) -> str:
    """Calcula SHA-256 determinista del contenido normativo extraido, ignorando tokens CSRF dinamicos."""
    if not raw_bytes.strip():
        return fallback_sha256
    try:
        html_text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return fallback_sha256
    cards, _, _ = _extract_cards_from_html_text(html_text)
    if not cards:
        return fallback_sha256
    canonical_bytes = json.dumps(cards, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return compute_sha256(canonical_bytes)


class GobPeMinsaConnector(SourceConnector):
    """Conector SRC-04 de metadatos y enlaces oficiales para normas legales del MINSA en Gob.pe."""

    def __init__(
        self,
        *,
        http_client: PoliteHttpClient | None = None,
        offline_html_path: Path | None = None,
        artifact_storage_dir: Path | None = None,
        listing_url: str = GOB_PE_MINSA_NORMAS_URL,
        start_date: str = "",
        end_date: str = "",
        norm_type_id: str = "",
        source_code: str = GOB_PE_SOURCE_CODE,
        resource_identifier: str = "gobpe-minsa-normas-legales",
    ) -> None:
        if http_client is None and offline_html_path is None:
            raise ValueError(
                "Debe proporcionar http_client (consulta controlada) u offline_html_path (modo offline)."
            )
        self.http_client = http_client
        self.offline_html_path = offline_html_path
        self.artifact_storage_dir = artifact_storage_dir
        self.target_url = build_gobpe_minsa_normas_url(
            base_url=listing_url,
            start_date=start_date,
            end_date=end_date,
            norm_type_id=norm_type_id,
        )
        assert_url_respects_gobpe_robots_rules(self.target_url)
        self.source_code = source_code
        self.resource_identifier = resource_identifier
        self._last_summary: dict[str, Any] = {}

    @classmethod
    def build_default_http_client(
        cls,
        *,
        user_agent: str = GOB_PE_DEFAULT_USER_AGENT,
        timeout_seconds: float = 20.0,
        max_retries: int = 3,
        default_min_delay_seconds: float = 5.0,
        respect_robots_txt: bool = True,
        **kwargs: Any,
    ) -> PoliteHttpClient:
        """Construye un PoliteHttpClient estricto para www.gob.pe (HTTPS, >=5 s, robots.txt)."""
        return PoliteHttpClient(
            user_agent=user_agent,
            timeout_seconds=timeout_seconds,
            max_retries=max_retries,
            default_min_delay_seconds=max(default_min_delay_seconds, 5.0),
            respect_robots_txt=respect_robots_txt,
            allowed_domains=GOB_PE_ALLOWED_DOMAINS,
            require_https=True,
            **kwargs,
        )

    def fetch_metadata(self) -> ResourceMetadata:
        assert_url_respects_gobpe_robots_rules(self.target_url)
        now_utc = datetime.now(timezone.utc)
        method = (
            "GOB_PE_MINSA_HTML_METADATA_LINK"
            if self.http_client is not None
            else "GOB_PE_MINSA_OFFLINE_HTML"
        )
        return ResourceMetadata(
            source_code=self.source_code,
            resource_identifier=self.resource_identifier,
            canonical_url=self.target_url,
            extraction_method=method,
            captured_at=now_utc,
            extra={
                "institution": GOB_PE_INSTITUTION,
                "redistribution_policy": "METADATA_AND_LINK",
                "legal_basis": "ART_9B_DL822",
                "pdf_downloaded": False,
            },
        )

    def _write_provenance_sidecar(
        self,
        *,
        metadata: ResourceMetadata,
        sha256: str,
        original_url: str,
        final_url: str,
        size_bytes: int,
        http_status: int | None,
        content_type: str,
        errors: list[str],
    ) -> str:
        """Escribe unicamente metadatos de procedencia JSON fuera de Git (sin HTML ni PDFs)."""
        if self.artifact_storage_dir is None:
            return ""
        source_dir = self.artifact_storage_dir / self.source_code
        source_dir.mkdir(parents=True, exist_ok=True)
        stamp = metadata.captured_at.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        short_hash = sha256[:16] if sha256 else "notmodified"
        sidecar_path = source_dir / f"{stamp}_{short_hash}.provenance.json"
        if not sidecar_path.exists():
            payload = {
                "source_code": metadata.source_code,
                "institution": GOB_PE_INSTITUTION,
                "resource_identifier": metadata.resource_identifier,
                "original_url": original_url,
                "final_url": final_url,
                "captured_at_utc": metadata.captured_at.astimezone(timezone.utc).isoformat(),
                "http_etag": metadata.http_etag,
                "http_last_modified": metadata.http_last_modified,
                "listing_html_sha256": sha256,
                "size_bytes": size_bytes,
                "content_type": content_type,
                "http_status": http_status,
                "extraction_method": metadata.extraction_method,
                "redistribution_policy": "METADATA_AND_LINK",
                "legal_basis": "ART_9B_DL822",
                "pdf_downloaded": False,
                "html_body_stored": False,
                "errors": errors,
            }
            sidecar_path.write_text(
                json.dumps(payload, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        return str(sidecar_path)

    def download_or_collect(
        self,
        metadata: ResourceMetadata,
        *,
        previous_etag: str = "",
        previous_last_modified: str = "",
    ) -> CollectedArtifact:
        assert_url_respects_gobpe_robots_rules(metadata.canonical_url)

        if self.http_client is not None:
            result = self.http_client.get(
                metadata.canonical_url,
                etag=previous_etag,
                last_modified=previous_last_modified,
            )
            assert_url_respects_gobpe_robots_rules(result.url)
            updated_meta = ResourceMetadata(
                source_code=metadata.source_code,
                resource_identifier=metadata.resource_identifier,
                canonical_url=result.url,
                extraction_method=metadata.extraction_method,
                captured_at=metadata.captured_at,
                source_published_at=metadata.source_published_at,
                http_etag=result.etag,
                http_last_modified=result.last_modified,
                extra={**metadata.extra, "attempts": result.attempts},
            )
            effective_sha = (
                ""
                if result.not_modified
                else _compute_canonical_listing_sha256(result.content, result.sha256)
            )
            sidecar_path = self._write_provenance_sidecar(
                metadata=updated_meta,
                sha256=effective_sha,
                original_url=result.original_url or metadata.canonical_url,
                final_url=result.url,
                size_bytes=result.size_bytes,
                http_status=result.status_code,
                content_type=result.content_type,
                errors=[],
            )
            return CollectedArtifact(
                metadata=updated_meta,
                raw_bytes=result.content,
                sha256=effective_sha,
                not_modified=result.not_modified,
                http_status=result.status_code,
                content_type=result.content_type,
                original_url=result.original_url or metadata.canonical_url,
                final_url=result.url,
                size_bytes=result.size_bytes,
                artifact_path=sidecar_path,
            )

        assert self.offline_html_path is not None
        raw_bytes = self.offline_html_path.read_bytes()
        raw_sha256 = compute_sha256(raw_bytes)
        sha256 = _compute_canonical_listing_sha256(raw_bytes, raw_sha256)
        sidecar_path = self._write_provenance_sidecar(
            metadata=metadata,
            sha256=sha256,
            original_url=metadata.canonical_url,
            final_url=metadata.canonical_url,
            size_bytes=len(raw_bytes),
            http_status=None,
            content_type="text/html; charset=utf-8",
            errors=[],
        )
        return CollectedArtifact(
            metadata=metadata,
            raw_bytes=raw_bytes,
            sha256=sha256,
            not_modified=False,
            http_status=None,
            content_type="text/html; charset=utf-8",
            original_url=metadata.canonical_url,
            final_url=metadata.canonical_url,
            size_bytes=len(raw_bytes),
            artifact_path=sidecar_path,
        )

    def parse_to_staging(
        self, artifact: CollectedArtifact
    ) -> tuple[list[dict[str, Any]], list[ConnectorIssue], str | None]:
        if artifact.not_modified:
            return [], [], None

        if not artifact.raw_bytes.strip():
            issue = ConnectorIssue(
                entity_type="Document",
                entity_id=artifact.metadata.resource_identifier,
                issue_code="EMPTY_FILE",
                severity="CRITICA",
                description="La respuesta HTML de Gob.pe/MINSA esta vacia.",
                is_blocking_error=True,
            )
            return [], [issue], "Respuesta HTML vacia."

        try:
            html_text = artifact.raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            issue = ConnectorIssue(
                entity_type="Document",
                entity_id=artifact.metadata.resource_identifier,
                issue_code="INVALID_ENCODING",
                severity="CRITICA",
                description=f"Codificacion UTF-8 invalida en HTML Gob.pe/MINSA: {exc}",
                is_blocking_error=True,
            )
            return [], [issue], f"Codificacion invalida: {exc}"

        parsed_rows, parse_issues, seen_cards_count = _extract_cards_from_html_text(html_text)
        if seen_cards_count == 0:
            issue = ConnectorIssue(
                entity_type="Document",
                entity_id=artifact.metadata.resource_identifier,
                issue_code="HTML_STRUCTURE_MISMATCH",
                severity="CRITICA",
                description=(
                    "No se encontraron tarjetas de normas legales de MINSA en el HTML consultado "
                    "(alerta de posible cambio de estructura en Gob.pe conforme a ADR-09)."
                ),
                is_blocking_error=True,
            )
            return [], [issue], "Estructura HTML inesperada: 0 normas detectadas."

        return parsed_rows, parse_issues, None

    def reconstruct_rows_from_factual_metadata(
        self, factual_items: list[tuple[str, dict[str, Any] | None]]
    ) -> tuple[list[dict[str, Any]], list[ConnectorIssue]]:
        """Reconstruye filas factuales para reprocesamiento desde Evidence sin HTML ni PDF.

        Cumple METADATA_AND_LINK: no inventa fechas, vigencia ni resumenes;
        si un registro factual esta incompleto o corrupto, registra incidencia
        sin generar fichas ficticias.
        """
        rows: list[dict[str, Any]] = []
        issues: list[ConnectorIssue] = []
        for ext_id, meta in factual_items:
            if not isinstance(meta, dict):
                issues.append(
                    ConnectorIssue(
                        entity_type="Document",
                        entity_id=ext_id,
                        issue_code="MISSING_FACTUAL_METADATA",
                        severity="ALTA",
                        description=(
                            f"Evidencia {ext_id} carece de factual_metadata_json "
                            f"para reprocesamiento controlado."
                        ),
                        is_blocking_error=True,
                    )
                )
                continue

            gobpe_id = str(meta.get("gobpe_numeric_id") or "").strip()
            if not gobpe_id:
                match = re.search(r"(\d+)$", ext_id)
                gobpe_id = match.group(1) if match else ""

            published_raw = str(
                meta.get("published_at_raw") or meta.get("published_at") or ""
            ).strip()
            rows.append(
                {
                    "gobpe_numeric_id": gobpe_id,
                    "external_record_id": str(meta.get("external_record_id") or ext_id),
                    "title_raw": str(meta.get("title") or ""),
                    "official_url": str(meta.get("official_url") or ""),
                    "pdf_url": str(meta.get("pdf_url") or ""),
                    "published_at_raw": published_raw,
                    "summary_excerpt_raw": "",
                }
            )
        return rows, issues

    def validate(
        self,
        artifact: CollectedArtifact,
        raw_rows: list[dict[str, Any]],
        parse_issues: list[ConnectorIssue],
        fatal_parse_error: str | None,
    ) -> ValidationResult:
        malformed_cards = sum(1 for i in parse_issues if i.issue_code == "MALFORMED_HTML_CARD")
        result = ValidationResult(
            issues=list(parse_issues),
            records_seen=len(raw_rows) + malformed_cards,
            errors_count=sum(1 for i in parse_issues if i.is_blocking_error),
            warnings_count=sum(1 for i in parse_issues if not i.is_blocking_error),
            fatal_file_error=fatal_parse_error,
        )
        if artifact.not_modified or fatal_parse_error:
            return result

        seen_by_id: dict[str, str] = {}
        deduped_featured_count = 0
        conflicting_duplicates = 0
        doc_type_counts: Counter[str] = Counter()
        with_pdf_link_count = 0

        for idx, raw_row in enumerate(raw_rows, start=1):
            entity_id = str(raw_row.get("external_record_id") or f"card-{idx}")
            try:
                validated = GobPeMinsaNormRow.model_validate(raw_row)
            except PydanticValidationError as exc:
                result.errors_count += 1
                first_err = exc.errors()[0]
                loc = ".".join(str(part) for part in first_err.get("loc", ()))
                result.issues.append(
                    ConnectorIssue(
                        entity_type="Document",
                        entity_id=entity_id,
                        issue_code="SCHEMA_VALIDATION_ERROR",
                        severity="ALTA",
                        description=f"Norma {idx} invalida ({loc}): {first_err['msg']}",
                        is_blocking_error=True,
                    )
                )
                continue

            normalized, warnings = validated.to_normalized_staging_payload(
                source_code=artifact.metadata.source_code,
                captured_from_url=artifact.metadata.canonical_url,
            )
            canonical_payload = json.dumps(
                normalized, sort_keys=True, ensure_ascii=False
            ).encode("utf-8")
            payload_sha = compute_sha256(canonical_payload)

            if validated.external_record_id in seen_by_id:
                if seen_by_id[validated.external_record_id] == payload_sha:
                    # Misma norma repetida en bloque destacados + listado general
                    deduped_featured_count += 1
                    continue
                conflicting_duplicates += 1
                result.errors_count += 1
                result.issues.append(
                    ConnectorIssue(
                        entity_type="Document",
                        entity_id=validated.external_record_id,
                        issue_code="DUPLICATE_NORM_ID",
                        severity="ALTA",
                        description=(
                            f"Identificador normativo duplicado con metadatos distintos: "
                            f"{validated.external_record_id}."
                        ),
                        is_blocking_error=True,
                    )
                )
                continue

            seen_by_id[validated.external_record_id] = payload_sha

            for code, sev, desc in warnings:
                result.warnings_count += 1
                result.issues.append(
                    ConnectorIssue(
                        entity_type="Document",
                        entity_id=validated.external_record_id,
                        issue_code=code,
                        severity=sev,
                        description=desc,
                        is_blocking_error=False,
                    )
                )

            doc_type_counts[normalized["document_type"]] += 1
            if normalized["pdf_url"]:
                with_pdf_link_count += 1

            result.valid_records.append(
                StagingRecord(
                    entity_type="Document",
                    external_record_id=validated.external_record_id,
                    source_url=validated.official_url,
                    payload_sha256=payload_sha,
                    raw_payload=raw_row,
                    normalized_data=normalized,
                )
            )

        self._last_summary = {
            "institution": GOB_PE_INSTITUTION,
            "redistribution_policy": "METADATA_AND_LINK",
            "legal_basis": "ART_9B_DL822",
            "pdf_downloaded": False,
            "document_type_counts": dict(doc_type_counts),
            "with_pdf_link_count": with_pdf_link_count,
            "deduped_featured_count": deduped_featured_count,
            "conflicting_duplicates": conflicting_duplicates,
            "validity_status_default": "NO_VERIFICADA",
            "auto_published": False,
        }
        return result

    def emit_run_report(
        self, artifact: CollectedArtifact, validation: ValidationResult
    ) -> RunReport:
        base = super().emit_run_report(artifact, validation)
        details = {
            "institution": GOB_PE_INSTITUTION,
            "original_url": artifact.original_url or artifact.metadata.canonical_url,
            "final_url": artifact.final_url or artifact.metadata.canonical_url,
            "http_status": artifact.http_status,
            "content_type": artifact.content_type,
            "size_bytes": artifact.size_bytes,
            "provenance_sidecar_path": artifact.artifact_path,
            "redistribution_policy": "METADATA_AND_LINK",
            "legal_basis": "ART_9B_DL822",
            "pdf_downloaded": False,
            "summary": self._last_summary,
        }
        return RunReport(
            source_code=base.source_code,
            resource_identifier=base.resource_identifier,
            canonical_url=base.canonical_url,
            extraction_method=base.extraction_method,
            captured_at=base.captured_at,
            resource_hash_sha256=base.resource_hash_sha256,
            http_etag=base.http_etag,
            http_last_modified=base.http_last_modified,
            not_modified=base.not_modified,
            records_seen=base.records_seen,
            valid_records_count=base.valid_records_count,
            errors_count=base.errors_count,
            warnings_count=base.warnings_count,
            validation_status=base.validation_status,
            approval_status="PENDING",
            fatal_error=base.fatal_error,
            details=details,
        )
