"""Contrato base desacoplado SourceConnector (ADR-09).

Ciclo contractual obligatorio:
fetch_metadata() -> download_or_collect() -> parse_to_staging() -> validate() -> emit_run_report()

Ningun conector tiene acceso a vistas ciudadanas ni puede publicar registros.
"""

from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def compute_sha256(payload: bytes) -> str:
    """Calcula el hash SHA-256 hexadecimal en minusculas de un recurso crudo."""
    return hashlib.sha256(payload).hexdigest()


@dataclass(frozen=True)
class ResourceMetadata:
    source_code: str
    resource_identifier: str
    canonical_url: str
    extraction_method: str
    captured_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    source_published_at: datetime | None = None
    http_etag: str = ""
    http_last_modified: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class CollectedArtifact:
    metadata: ResourceMetadata
    raw_bytes: bytes
    sha256: str
    not_modified: bool = False
    http_status: int | None = None
    content_type: str = ""
    original_url: str = ""
    final_url: str = ""
    size_bytes: int = 0
    artifact_path: str = ""


@dataclass(frozen=True)
class ConnectorIssue:
    entity_type: str
    entity_id: str
    issue_code: str
    severity: str  # CRITICA | ALTA | MEDIA | BAJA
    description: str
    is_blocking_error: bool = False


@dataclass(frozen=True)
class StagingRecord:
    entity_type: str
    external_record_id: str
    source_url: str
    payload_sha256: str
    raw_payload: dict[str, Any]
    normalized_data: dict[str, Any]


@dataclass
class ValidationResult:
    valid_records: list[StagingRecord] = field(default_factory=list)
    issues: list[ConnectorIssue] = field(default_factory=list)
    records_seen: int = 0
    errors_count: int = 0
    warnings_count: int = 0
    fatal_file_error: str | None = None

    @property
    def validation_status(self) -> str:
        if self.fatal_file_error or (self.errors_count > 0 and not self.valid_records):
            return "FAILED"
        if self.errors_count > 0 or self.warnings_count > 0:
            return "PASSED_WITH_WARNINGS"
        return "PASSED"


@dataclass(frozen=True)
class RunReport:
    source_code: str
    resource_identifier: str
    canonical_url: str
    extraction_method: str
    captured_at: datetime
    resource_hash_sha256: str
    http_etag: str
    http_last_modified: str
    not_modified: bool
    records_seen: int
    valid_records_count: int
    errors_count: int
    warnings_count: int
    validation_status: str
    approval_status: str = "PENDING"  # Invariante: ningun conector aprueba ni publica
    fatal_error: str | None = None
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "source_code": self.source_code,
            "resource_identifier": self.resource_identifier,
            "canonical_url": self.canonical_url,
            "extraction_method": self.extraction_method,
            "captured_at": self.captured_at.isoformat(),
            "resource_hash_sha256": self.resource_hash_sha256,
            "http_etag": self.http_etag,
            "http_last_modified": self.http_last_modified,
            "not_modified": self.not_modified,
            "records_seen": self.records_seen,
            "valid_records_count": self.valid_records_count,
            "errors_count": self.errors_count,
            "warnings_count": self.warnings_count,
            "validation_status": self.validation_status,
            "approval_status": self.approval_status,
            "fatal_error": self.fatal_error,
        }
        if self.details:
            payload["details"] = self.details
        return payload


class SourceConnector(ABC):
    """Interfaz abstracta obligatoria para todos los conectores de SANVIA."""

    @abstractmethod
    def fetch_metadata(self) -> ResourceMetadata:
        """Obtiene o construye metadatos de identificacion y procedencia."""

    @abstractmethod
    def download_or_collect(
        self,
        metadata: ResourceMetadata,
        *,
        previous_etag: str = "",
        previous_last_modified: str = "",
    ) -> CollectedArtifact:
        """Recolecta el recurso crudo, calcula SHA-256 y detecta 304 si aplica."""

    @abstractmethod
    def parse_to_staging(
        self, artifact: CollectedArtifact
    ) -> tuple[list[dict[str, Any]], list[ConnectorIssue], str | None]:
        """Interpreta el artefacto crudo en filas candidatas de staging."""

    @abstractmethod
    def validate(
        self,
        artifact: CollectedArtifact,
        raw_rows: list[dict[str, Any]],
        parse_issues: list[ConnectorIssue],
        fatal_parse_error: str | None,
    ) -> ValidationResult:
        """Valida filas con Pydantic y reglas deterministas sin alterar fuente."""

    def emit_run_report(
        self, artifact: CollectedArtifact, validation: ValidationResult
    ) -> RunReport:
        """Construye el informe estructurado final con approval_status=PENDING."""
        return RunReport(
            source_code=artifact.metadata.source_code,
            resource_identifier=artifact.metadata.resource_identifier,
            canonical_url=artifact.metadata.canonical_url,
            extraction_method=artifact.metadata.extraction_method,
            captured_at=artifact.metadata.captured_at,
            resource_hash_sha256=artifact.sha256,
            http_etag=artifact.metadata.http_etag,
            http_last_modified=artifact.metadata.http_last_modified,
            not_modified=artifact.not_modified,
            records_seen=validation.records_seen,
            valid_records_count=len(validation.valid_records),
            errors_count=validation.errors_count,
            warnings_count=validation.warnings_count,
            validation_status="PASSED" if artifact.not_modified else validation.validation_status,
            approval_status="PENDING",
            fatal_error=validation.fatal_file_error,
        )
