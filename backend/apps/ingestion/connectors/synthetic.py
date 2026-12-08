"""Conector sintetico offline (fixtures CSV/JSON/HTML + soporte HTTP simulado).

Permite demostrar el contrato completo SourceConnector sin descargar datos
reales de RENIPRESS, Gob.pe ni IGN.
"""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup
from pydantic import ValidationError as PydanticValidationError

from apps.validation.schemas import SyntheticDocumentRow, SyntheticEstablishmentRow

from .base import (
    CollectedArtifact,
    ConnectorIssue,
    ResourceMetadata,
    SourceConnector,
    StagingRecord,
    ValidationResult,
    compute_sha256,
)
from .http_client import PoliteHttpClient


class SyntheticFixtureConnector(SourceConnector):
    """Conector de referencia offline para pruebas reproducibles en Windows."""

    def __init__(
        self,
        *,
        source_code: str,
        resource_identifier: str,
        canonical_url: str,
        fixture_format: str,  # "CSV" | "JSON" | "HTML"
        entity_kind: str = "Establishment",  # "Establishment" | "Document"
        fixture_path: Path | None = None,
        http_client: PoliteHttpClient | None = None,
    ) -> None:
        if fixture_path is None and http_client is None:
            raise ValueError("Debe especificarse fixture_path (offline) o http_client (mock).")
        self.source_code = source_code
        self.resource_identifier = resource_identifier
        self.canonical_url = canonical_url
        self.fixture_format = fixture_format.upper()
        self.entity_kind = entity_kind
        self.fixture_path = fixture_path
        self.http_client = http_client

    def fetch_metadata(self) -> ResourceMetadata:
        method = (
            f"HTTP_MOCK_{self.fixture_format}"
            if self.http_client is not None
            else f"OFFLINE_FIXTURE_{self.fixture_format}"
        )
        return ResourceMetadata(
            source_code=self.source_code,
            resource_identifier=self.resource_identifier,
            canonical_url=self.canonical_url,
            extraction_method=method,
        )

    def download_or_collect(
        self,
        metadata: ResourceMetadata,
        *,
        previous_etag: str = "",
        previous_last_modified: str = "",
    ) -> CollectedArtifact:
        if self.http_client is not None:
            result = self.http_client.get(
                metadata.canonical_url,
                etag=previous_etag,
                last_modified=previous_last_modified,
            )
            updated_meta = ResourceMetadata(
                source_code=metadata.source_code,
                resource_identifier=metadata.resource_identifier,
                canonical_url=result.url,
                extraction_method=metadata.extraction_method,
                captured_at=metadata.captured_at,
                source_published_at=metadata.source_published_at,
                http_etag=result.etag,
                http_last_modified=result.last_modified,
                extra={"attempts": result.attempts},
            )
            return CollectedArtifact(
                metadata=updated_meta,
                raw_bytes=result.content,
                sha256=result.sha256,
                not_modified=result.not_modified,
                http_status=result.status_code,
                content_type=result.content_type,
            )

        assert self.fixture_path is not None
        raw_bytes = self.fixture_path.read_bytes()
        return CollectedArtifact(
            metadata=metadata,
            raw_bytes=raw_bytes,
            sha256=compute_sha256(raw_bytes),
            not_modified=False,
            http_status=None,
            content_type=f"application/{self.fixture_format.lower()}",
        )

    def parse_to_staging(
        self, artifact: CollectedArtifact
    ) -> tuple[list[dict[str, Any]], list[ConnectorIssue], str | None]:
        if artifact.not_modified:
            return [], [], None

        if not artifact.raw_bytes.strip():
            issue = ConnectorIssue(
                entity_type=self.entity_kind,
                entity_id=artifact.metadata.resource_identifier,
                issue_code="EMPTY_FILE",
                severity="CRITICA",
                description="El archivo fixture esta vacio.",
                is_blocking_error=True,
            )
            return [], [issue], "Archivo vacio."

        try:
            text = artifact.raw_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            issue = ConnectorIssue(
                entity_type=self.entity_kind,
                entity_id=artifact.metadata.resource_identifier,
                issue_code="INVALID_ENCODING",
                severity="CRITICA",
                description=f"Codificacion UTF-8 invalida: {exc}",
                is_blocking_error=True,
            )
            return [], [issue], f"Codificacion invalida: {exc}"

        if self.fixture_format == "CSV":
            reader = csv.DictReader(io.StringIO(text))
            if not reader.fieldnames or "external_record_id" not in reader.fieldnames:
                issue = ConnectorIssue(
                    entity_type=self.entity_kind,
                    entity_id=artifact.metadata.resource_identifier,
                    issue_code="INVALID_CSV_HEADER",
                    severity="CRITICA",
                    description="Cabecera CSV invalida o sin columna external_record_id.",
                    is_blocking_error=True,
                )
                return [], [issue], "Cabecera CSV invalida."
            return [dict(row) for row in reader], [], None

        if self.fixture_format == "JSON":
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError as exc:
                issue = ConnectorIssue(
                    entity_type=self.entity_kind,
                    entity_id=artifact.metadata.resource_identifier,
                    issue_code="INVALID_JSON",
                    severity="CRITICA",
                    description=f"JSON malformado: {exc}",
                    is_blocking_error=True,
                )
                return [], [issue], f"JSON malformado: {exc}"
            if not isinstance(parsed, list):
                issue = ConnectorIssue(
                    entity_type=self.entity_kind,
                    entity_id=artifact.metadata.resource_identifier,
                    issue_code="INVALID_JSON_STRUCTURE",
                    severity="CRITICA",
                    description="Se esperaba una lista JSON de registros sinteticos.",
                    is_blocking_error=True,
                )
                return [], [issue], "Estructura JSON invalida."
            return [row for row in parsed if isinstance(row, dict)], [], None

        if self.fixture_format == "HTML":
            soup = BeautifulSoup(text, "html.parser")
            items = soup.select("article.norm-item")
            if not items:
                issue = ConnectorIssue(
                    entity_type=self.entity_kind,
                    entity_id=artifact.metadata.resource_identifier,
                    issue_code="HTML_STRUCTURE_MISMATCH",
                    severity="CRITICA",
                    description="No se encontraron nodos article.norm-item en el HTML sintetico.",
                    is_blocking_error=True,
                )
                return [], [issue], "Estructura HTML inesperada."
            rows: list[dict[str, Any]] = []
            for node in items:
                link = node.select_one("a.official-link")
                rows.append(
                    {
                        "external_record_id": node.get("data-id", "").strip(),
                        "norm_number": (node.select_one(".norm-number").get_text(strip=True) if node.select_one(".norm-number") else ""),
                        "title": (node.select_one(".norm-title").get_text(strip=True) if node.select_one(".norm-title") else ""),
                        "document_type": node.get("data-type", "").strip(),
                        "official_url": link.get("href", "").strip() if link else "",
                        "published_at": node.get("data-published") or None,
                    }
                )
            return rows, [], None

        return [], [], f"Formato no soportado: {self.fixture_format}"

    def reconstruct_rows_from_factual_metadata(
        self, factual_items: list[tuple[str, dict[str, Any] | None]]
    ) -> tuple[list[dict[str, Any]], list[ConnectorIssue]]:
        """Reconstruye filas factuales sinteticas desde Evidence sin HTML almacenado."""
        rows: list[dict[str, Any]] = []
        issues: list[ConnectorIssue] = []
        for ext_id, meta in factual_items:
            if not isinstance(meta, dict):
                issues.append(
                    ConnectorIssue(
                        entity_type=self.entity_kind,
                        entity_id=ext_id,
                        issue_code="MISSING_FACTUAL_METADATA",
                        severity="ALTA",
                        description=f"Evidencia {ext_id} sin factual_metadata_json.",
                        is_blocking_error=True,
                    )
                )
                continue
            if self.entity_kind == "Document":
                rows.append(
                    {
                        "external_record_id": str(meta.get("external_record_id") or ext_id),
                        "norm_number": str(meta.get("norm_number") or ""),
                        "title": str(meta.get("title") or ""),
                        "document_type": str(meta.get("document_type") or ""),
                        "official_url": str(meta.get("official_url") or ""),
                        "published_at": meta.get("published_at"),
                    }
                )
            else:
                norm = meta.get("normalized_data") if isinstance(meta.get("normalized_data"), dict) else meta
                rows.append(dict(norm))
        return rows, issues

    def validate(
        self,
        artifact: CollectedArtifact,
        raw_rows: list[dict[str, Any]],
        parse_issues: list[ConnectorIssue],
        fatal_parse_error: str | None,
    ) -> ValidationResult:
        result = ValidationResult(
            issues=list(parse_issues),
            records_seen=len(raw_rows),
            errors_count=sum(1 for i in parse_issues if i.is_blocking_error),
            warnings_count=sum(1 for i in parse_issues if not i.is_blocking_error),
            fatal_file_error=fatal_parse_error,
        )
        if artifact.not_modified or fatal_parse_error:
            return result

        schema_cls = (
            SyntheticEstablishmentRow
            if self.entity_kind == "Establishment"
            else SyntheticDocumentRow
        )

        for index, raw_row in enumerate(raw_rows, start=1):
            ext_id = str(raw_row.get("external_record_id") or f"row-{index}")
            try:
                validated = schema_cls.model_validate(raw_row)
            except PydanticValidationError as exc:
                result.errors_count += 1
                result.issues.append(
                    ConnectorIssue(
                        entity_type=self.entity_kind,
                        entity_id=ext_id,
                        issue_code="SCHEMA_VALIDATION_ERROR",
                        severity="ALTA",
                        description=f"Fila {index} invalida: {exc.errors()[0]['msg']}",
                        is_blocking_error=True,
                    )
                )
                continue

            if isinstance(validated, SyntheticEstablishmentRow):
                for code, sev, desc in validated.evaluate_spatial_warnings():
                    result.warnings_count += 1
                    result.issues.append(
                        ConnectorIssue(
                            entity_type=self.entity_kind,
                            entity_id=validated.external_record_id,
                            issue_code=code,
                            severity=sev,
                            description=desc,
                            is_blocking_error=False,
                        )
                    )

            canonical_payload = json.dumps(raw_row, sort_keys=True, ensure_ascii=False).encode("utf-8")
            normalized = validated.model_dump(mode="json")
            if isinstance(validated, SyntheticEstablishmentRow):
                normalized["phone_is_placeholder"] = validated.phone_is_placeholder

            result.valid_records.append(
                StagingRecord(
                    entity_type=self.entity_kind,
                    external_record_id=validated.external_record_id,
                    source_url=artifact.metadata.canonical_url,
                    payload_sha256=compute_sha256(canonical_payload),
                    raw_payload=raw_row,
                    normalized_data=normalized,
                )
            )

        return result
