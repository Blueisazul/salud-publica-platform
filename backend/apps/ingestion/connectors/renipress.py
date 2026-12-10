"""Conector real SRC-01 — RENIPRESS / SUSALUD via Plataforma Nacional de Datos Abiertos (PNDA).

Cumple ADR-04, ADR-06, ADR-09 y ADR-11:
- Implementa el contrato comun SourceConnector sin modificar la interfaz contractual.
- Reutiliza PoliteHttpClient (User-Agent SANVIA, timeout, reintentos con backoff+jitter,
  concurrencia 1/dominio, robots.txt + Crawl-delay, ETag/Last-Modified/HTTP 304,
  verificacion de dominio/HTTPS y descarga streaming con control de truncamiento).
- Conserva el archivo CSV original separado del procesamiento en un directorio local
  controlado fuera de Git sin sobrescribir evidencias previas.
- Excluye explicitamente fotografias (IMAGEN_1..3 y FE_ACT_IMAGEN_1..3).
- Procesa con csv de la biblioteca estandar (sin pandas) y valida con Pydantic
  (RenipressEstablishmentRow) preservando valores originales y normalizados.
- Nunca aprueba ni publica automaticamente (approval_status=PENDING).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import shutil
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from pydantic import ValidationError as PydanticValidationError

from apps.validation.geo_quality import (
    EXCESSIVE_OUT_OF_PERU_MIN_SAMPLES,
    EXCESSIVE_OUT_OF_PERU_RATIO,
    compute_cluster_id,
    rounded_coordinate_key,
)
from apps.validation.schemas import RenipressEstablishmentRow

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
from .http_client import DisallowedDomainError, PoliteHttpClient

RENIPRESS_SOURCE_CODE = "SRC-01"
RENIPRESS_DATASET_ID = "1e0be7ce-922c-4a84-a434-619d7d9987f9"
RENIPRESS_DATASET_URL = (
    "https://www.datosabiertos.gob.pe/dataset/"
    "registro-nacional-de-entidades-prestadoras-de-servicios-de-salud-renipress"
)
RENIPRESS_DCAT_XML_URL = f"{RENIPRESS_DATASET_URL}.xml"
RENIPRESS_ALLOWED_DOMAINS = ("www.datosabiertos.gob.pe",)
# Producto RFC 9110 honesto de SANVIA (verificado HTTP 200 frente al WAF de PNDA sin suplantacion)
RENIPRESS_DEFAULT_USER_AGENT = "SANVIA/0.1"
RENIPRESS_LICENSE_NAME = "Open Data Commons Attribution License (ODC-By)"

REQUIRED_CSV_COLUMNS: tuple[str, ...] = (
    "INSTITUCION",
    "COD_IPRESS",
    "NOMBRE",
    "CLASIFICACION",
    "TIPO_ESTABLECIMIENTO",
    "DEPARTAMENTO",
    "PROVINCIA",
    "DISTRITO",
    "UBIGEO",
    "DIRECCION",
    "CATEGORIA",
    "TELEFONO",
    "HORARIO",
    "INICIO_ACTIVIDAD",
    "ESTADO",
    "NORTE",
    "ESTE",
)

OPTIONAL_CSV_COLUMNS: tuple[str, ...] = (
    "CO_DISA",
    "COD_RED",
    "COD_MICRORRED",
    "DISA",
    "RED",
    "MICRORED",
    "COD_UE",
    "UNIDAD_EJECUTORA",
)

# Columnas de fotografias excluidas por politica legal/ADR-09 (sin licencia verificada)
EXCLUDED_IMAGE_COLUMNS: frozenset[str] = frozenset(
    {
        "IMAGEN_1",
        "FE_ACT_IMAGEN_1",
        "IMAGEN_2",
        "FE_ACT_IMAGEN_2",
        "IMAGEN_3",
        "FE_ACT_IMAGEN_3",
    }
)

ALL_KNOWN_CSV_COLUMNS: frozenset[str] = (
    frozenset(REQUIRED_CSV_COLUMNS)
    | frozenset(OPTIONAL_CSV_COLUMNS)
    | EXCLUDED_IMAGE_COLUMNS
)

DCAT_NS = {
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "dcat": "http://www.w3.org/ns/dcat#",
    "dct": "http://purl.org/dc/terms/",
    "foaf": "http://xmlns.com/foaf/0.1/",
}


class LicenseVerificationError(PermissionError):
    """Lanzado cuando la licencia ODC-By esperada no puede verificarse en la fuente."""


class MetadataVerificationError(ValueError):
    """Lanzado cuando el metadato DCAT XML no coincide con el recurso oficial esperado."""


@dataclass(frozen=True)
class DcatCsvDistribution:
    resource_id: str
    title: str
    download_url: str
    issued: str
    modified: str
    byte_size: int | None
    media_type: str


def _parse_iso_datetime(value: str) -> datetime | None:
    cleaned = value.strip()
    if not cleaned:
        return None
    try:
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except ValueError:
        return None


def _extract_filename_date_key(download_url: str) -> tuple[int, int, int]:
    """Extrae fecha DD-MM-YYYY de RENIPRESS_DD-MM-YYYY.csv para ordenar cortes."""
    match = re.search(r"(\d{2})-(\d{2})-(\d{4})\.csv$", download_url, flags=re.IGNORECASE)
    if not match:
        return (0, 0, 0)
    day, month, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
    return (year, month, day)


def _safe_filename_from_url(url: str, fallback: str = "renipress.csv") -> str:
    parsed = urlparse(url)
    candidate = Path(parsed.path).name
    if not candidate:
        return fallback
    sanitized = re.sub(r"[^A-Za-z0-9._-]", "_", candidate)
    return sanitized or fallback


def parse_renipress_dcat_xml(
    xml_bytes: bytes,
    *,
    expected_dataset_id: str = RENIPRESS_DATASET_ID,
    allowed_domains: tuple[str, ...] = RENIPRESS_ALLOWED_DOMAINS,
) -> tuple[dict[str, Any], DcatCsvDistribution]:
    """Parsea el DCAT XML oficial de PNDA y selecciona el corte CSV vigente mas reciente."""
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        raise MetadataVerificationError(f"DCAT XML malformado: {exc}") from exc

    dataset_el = root.find("dcat:Dataset", DCAT_NS)
    if dataset_el is None:
        raise MetadataVerificationError("DCAT XML sin nodo dcat:Dataset.")

    dataset_id = (dataset_el.findtext("dct:identifier", default="", namespaces=DCAT_NS) or "").strip()
    if expected_dataset_id and dataset_id != expected_dataset_id:
        raise MetadataVerificationError(
            f"Identificador de dataset inesperado en DCAT XML: {dataset_id!r} "
            f"(esperado: {expected_dataset_id!r})."
        )

    dataset_info = {
        "dataset_id": dataset_id,
        "dataset_title": (dataset_el.findtext("dct:title", default="", namespaces=DCAT_NS) or "").strip(),
        "dataset_modified": (dataset_el.findtext("dct:modified", default="", namespaces=DCAT_NS) or "").strip(),
        "dataset_issued": (dataset_el.findtext("dct:issued", default="", namespaces=DCAT_NS) or "").strip(),
        "accrual_periodicity": (
            dataset_el.findtext("dct:accrualPeriodicity", default="", namespaces=DCAT_NS) or ""
        ).strip(),
        "publisher": (dataset_el.findtext("dct:publisher", default="", namespaces=DCAT_NS) or "").strip(),
    }

    csv_candidates: list[DcatCsvDistribution] = []
    rdf_about_key = f"{{{DCAT_NS['rdf']}}}about"
    rdf_resource_key = f"{{{DCAT_NS['rdf']}}}resource"

    for dist_el in root.findall("dcat:Distribution", DCAT_NS):
        dl_el = dist_el.find("dcat:downloadURL", DCAT_NS)
        dl_url = dl_el.attrib.get(rdf_resource_key, "").strip() if dl_el is not None else ""
        fmt = (dist_el.findtext("dct:format", default="", namespaces=DCAT_NS) or "").strip().lower()
        media_type = (dist_el.findtext("dcat:mediaType", default="", namespaces=DCAT_NS) or "").strip()
        if not dl_url:
            continue
        if fmt != "csv" and not dl_url.lower().endswith(".csv"):
            continue

        parsed_dl = urlparse(dl_url)
        host = parsed_dl.netloc.lower().split(":")[0]
        if parsed_dl.scheme.lower() != "https" or host not in {d.lower() for d in allowed_domains}:
            raise DisallowedDomainError(
                f"Distribucion CSV apunta a esquema/dominio no autorizado: {dl_url}"
            )

        about_url = dist_el.attrib.get(rdf_about_key, "").strip()
        res_id = about_url.rstrip("/").split("/")[-1] if about_url else _safe_filename_from_url(dl_url)
        byte_raw = (dist_el.findtext("dcat:byteSize", default="", namespaces=DCAT_NS) or "").strip()
        byte_size = int(byte_raw) if byte_raw.isdigit() else None

        csv_candidates.append(
            DcatCsvDistribution(
                resource_id=res_id,
                title=(dist_el.findtext("dct:title", default="", namespaces=DCAT_NS) or "").strip(),
                download_url=dl_url,
                issued=(dist_el.findtext("dct:issued", default="", namespaces=DCAT_NS) or "").strip(),
                modified=(dist_el.findtext("dct:modified", default="", namespaces=DCAT_NS) or "").strip(),
                byte_size=byte_size,
                media_type=media_type or "text/csv",
            )
        )

    if not csv_candidates:
        raise MetadataVerificationError("DCAT XML no contiene distribuciones CSV descargables.")

    latest = max(
        csv_candidates,
        key=lambda d: (_extract_filename_date_key(d.download_url), d.modified, d.issued, d.title),
    )
    dataset_info["distributions_csv_count"] = len(csv_candidates)
    return dataset_info, latest


def verify_pnda_odc_by_license_html(html_text: str) -> dict[str, Any]:
    """Verifica con BeautifulSoup4 la declaracion explicita de licencia ODC-By en la ficha PNDA."""
    soup = BeautifulSoup(html_text, "html.parser")
    matched_links: list[dict[str, str]] = []
    for anchor in soup.find_all("a", href=True):
        href = str(anchor.get("href", "")).strip()
        text = anchor.get_text(" ", strip=True)
        if (
            "opendefinition.org/licenses/odc-by" in href.lower()
            or "opendatacommons.org/licenses/by" in href.lower()
            or "open data commons attribution" in text.lower()
        ):
            matched_links.append({"text": text, "href": href})

    if not matched_links:
        raise LicenseVerificationError(
            "No se pudo verificar la declaracion explicita de licencia ODC-By "
            "en la ficha oficial PNDA de RENIPRESS."
        )
    return {
        "verified": True,
        "license_type": "ODC_BY",
        "license_label": RENIPRESS_LICENSE_NAME,
        "evidence_links": matched_links,
    }


def _compute_file_sha256(path: Path, chunk_size: int = 65536) -> tuple[str, int]:
    hasher = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            hasher.update(chunk)
            size += len(chunk)
    return hasher.hexdigest(), size


class RenipressPndaConnector(SourceConnector):
    """Conector oficial SRC-01 RENIPRESS (PNDA / SUSALUD) hacia staging."""

    def __init__(
        self,
        *,
        http_client: PoliteHttpClient | None = None,
        offline_csv_path: Path | None = None,
        offline_dcat_xml_path: Path | None = None,
        artifact_storage_dir: Path | None = None,
        dcat_xml_url: str = RENIPRESS_DCAT_XML_URL,
        dataset_url: str = RENIPRESS_DATASET_URL,
        verify_license_page: bool = True,
        source_code: str = RENIPRESS_SOURCE_CODE,
        resource_identifier: str = "renipress-pnda-csv",
    ) -> None:
        if http_client is None and offline_csv_path is None:
            raise ValueError(
                "Debe proporcionar http_client (adquisicion controlada) u offline_csv_path (modo offline)."
            )
        self.http_client = http_client
        self.offline_csv_path = offline_csv_path
        self.offline_dcat_xml_path = offline_dcat_xml_path
        self.artifact_storage_dir = artifact_storage_dir
        self.dcat_xml_url = dcat_xml_url
        self.dataset_url = dataset_url
        self.verify_license_page = verify_license_page
        self.source_code = source_code
        self.resource_identifier = resource_identifier
        self._last_summary: dict[str, Any] = {}

    @classmethod
    def build_default_http_client(
        cls,
        *,
        user_agent: str = RENIPRESS_DEFAULT_USER_AGENT,
        timeout_seconds: float = 30.0,
        max_retries: int = 3,
        respect_robots_txt: bool = True,
        **kwargs: Any,
    ) -> PoliteHttpClient:
        """Construye un PoliteHttpClient acotado a HTTPS y dominio oficial de PNDA."""
        return PoliteHttpClient(
            user_agent=user_agent,
            timeout_seconds=timeout_seconds,
            max_retries=max_retries,
            respect_robots_txt=respect_robots_txt,
            allowed_domains=RENIPRESS_ALLOWED_DOMAINS,
            require_https=True,
            **kwargs,
        )

    def fetch_metadata(self) -> ResourceMetadata:
        now_utc = datetime.now(timezone.utc)

        if self.http_client is not None:
            license_info: dict[str, Any] = {
                "verified": False,
                "license_type": "ODC_BY",
                "license_label": RENIPRESS_LICENSE_NAME,
            }
            if self.verify_license_page:
                html_res = self.http_client.get(self.dataset_url)
                license_info = verify_pnda_odc_by_license_html(
                    html_res.content.decode("utf-8", errors="replace")
                )

            dcat_res = self.http_client.get(self.dcat_xml_url)
            dataset_info, latest = parse_renipress_dcat_xml(dcat_res.content)
            return ResourceMetadata(
                source_code=self.source_code,
                resource_identifier=self.resource_identifier,
                canonical_url=latest.download_url,
                extraction_method="RENIPRESS_PNDA_DCAT_CSV_STREAM",
                captured_at=now_utc,
                source_published_at=_parse_iso_datetime(latest.modified or latest.issued),
                extra={
                    "dataset_url": self.dataset_url,
                    "dcat_xml_url": self.dcat_xml_url,
                    "dcat_xml_sha256": dcat_res.sha256,
                    "distribution_resource_id": latest.resource_id,
                    "distribution_title": latest.title,
                    "distribution_modified": latest.modified,
                    "distribution_issued": latest.issued,
                    "declared_byte_size": latest.byte_size,
                    "dataset": dataset_info,
                    "license": license_info,
                },
            )

        assert self.offline_csv_path is not None
        extra: dict[str, Any] = {
            "offline_csv_path": str(self.offline_csv_path),
            "distribution_title": self.offline_csv_path.name,
            "license": {
                "verified": True,
                "license_type": "ODC_BY",
                "license_label": RENIPRESS_LICENSE_NAME,
                "mode": "offline_fixture",
            },
        }
        canonical_url = f"https://www.datosabiertos.gob.pe/sites/default/files/{self.offline_csv_path.name}"
        published_at: datetime | None = None
        if self.offline_dcat_xml_path is not None:
            dataset_info, latest = parse_renipress_dcat_xml(self.offline_dcat_xml_path.read_bytes())
            canonical_url = latest.download_url
            published_at = _parse_iso_datetime(latest.modified or latest.issued)
            extra.update(
                {
                    "distribution_resource_id": latest.resource_id,
                    "distribution_title": latest.title,
                    "distribution_modified": latest.modified,
                    "declared_byte_size": latest.byte_size,
                    "dataset": dataset_info,
                }
            )

        return ResourceMetadata(
            source_code=self.source_code,
            resource_identifier=self.resource_identifier,
            canonical_url=canonical_url,
            extraction_method="RENIPRESS_OFFLINE_CSV",
            captured_at=now_utc,
            source_published_at=published_at,
            extra=extra,
        )

    def _preserve_artifact_and_sidecar(
        self,
        *,
        staged_file: Path,
        sha256: str,
        metadata: ResourceMetadata,
        original_url: str,
        final_url: str,
        size_bytes: int,
        http_status: int | None,
        content_type: str,
        errors: list[str],
        move_staged: bool = False,
    ) -> Path:
        """Conserva el archivo original sin sobrescribir evidencias previas y escribe metadatos JSON."""
        assert self.artifact_storage_dir is not None
        source_dir = self.artifact_storage_dir / self.source_code
        source_dir.mkdir(parents=True, exist_ok=True)

        safe_name = _safe_filename_from_url(final_url or original_url, fallback="renipress.csv")
        prefix = f"{sha256[:16]}_"
        immutable_name = safe_name if safe_name.startswith(prefix) else f"{prefix}{safe_name}"
        final_artifact_path = source_dir / immutable_name

        if final_artifact_path.exists():
            # Nunca sobrescribir una evidencia anterior ya conservada; limpiar solo temporales entrantes
            if move_staged and staged_file.resolve() != final_artifact_path.resolve():
                staged_file.unlink(missing_ok=True)
        else:
            if move_staged:
                staged_file.replace(final_artifact_path)
            else:
                shutil.copy2(staged_file, final_artifact_path)

        stamp = metadata.captured_at.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        sidecar_path = source_dir / f"{stamp}_{sha256[:16]}.evidence.json"
        if not sidecar_path.exists():
            sidecar_payload = {
                "source_code": metadata.source_code,
                "resource_identifier": metadata.resource_identifier,
                "resource_version": metadata.extra.get("distribution_resource_id")
                or metadata.extra.get("distribution_title", ""),
                "original_url": original_url,
                "final_url": final_url,
                "captured_at_utc": metadata.captured_at.astimezone(timezone.utc).isoformat(),
                "source_published_at": (
                    metadata.source_published_at.isoformat()
                    if metadata.source_published_at is not None
                    else None
                ),
                "http_etag": metadata.http_etag,
                "http_last_modified": metadata.http_last_modified,
                "size_bytes": size_bytes,
                "sha256": sha256,
                "content_type": content_type,
                "http_status": http_status,
                "extraction_method": metadata.extraction_method,
                "artifact_path": str(final_artifact_path),
                "license": metadata.extra.get("license", {}),
                "errors": errors,
            }
            sidecar_path.write_text(
                json.dumps(sidecar_payload, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        return final_artifact_path

    def download_or_collect(
        self,
        metadata: ResourceMetadata,
        *,
        previous_etag: str = "",
        previous_last_modified: str = "",
    ) -> CollectedArtifact:
        if self.http_client is not None:
            if self.artifact_storage_dir is not None:
                source_dir = self.artifact_storage_dir / self.source_code
                source_dir.mkdir(parents=True, exist_ok=True)
                stamp = metadata.captured_at.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ%f")
                temp_dest = source_dir / f"_incoming_{stamp}.csv"
                result = self.http_client.download_to_file(
                    metadata.canonical_url,
                    temp_dest,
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
                    extra={**metadata.extra, "attempts": result.attempts},
                )
                if result.not_modified:
                    temp_dest.unlink(missing_ok=True)
                    return CollectedArtifact(
                        metadata=updated_meta,
                        raw_bytes=b"",
                        sha256="",
                        not_modified=True,
                        http_status=result.status_code,
                        content_type=result.content_type,
                        original_url=metadata.canonical_url,
                        final_url=result.url,
                        size_bytes=0,
                        artifact_path="",
                    )

                final_path = self._preserve_artifact_and_sidecar(
                    staged_file=temp_dest,
                    sha256=result.sha256,
                    metadata=updated_meta,
                    original_url=result.original_url or metadata.canonical_url,
                    final_url=result.url,
                    size_bytes=result.size_bytes,
                    http_status=result.status_code,
                    content_type=result.content_type,
                    errors=[],
                    move_staged=True,
                )
                return CollectedArtifact(
                    metadata=updated_meta,
                    raw_bytes=b"",
                    sha256=result.sha256,
                    not_modified=False,
                    http_status=result.status_code,
                    content_type=result.content_type,
                    original_url=result.original_url or metadata.canonical_url,
                    final_url=result.url,
                    size_bytes=result.size_bytes,
                    artifact_path=str(final_path),
                )

            # Sin artifact_storage_dir: uso en memoria (pruebas HTTP simuladas pequenas)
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
                extra={**metadata.extra, "attempts": result.attempts},
            )
            return CollectedArtifact(
                metadata=updated_meta,
                raw_bytes=result.content,
                sha256=result.sha256,
                not_modified=result.not_modified,
                http_status=result.status_code,
                content_type=result.content_type,
                original_url=result.original_url or metadata.canonical_url,
                final_url=result.url,
                size_bytes=result.size_bytes,
                artifact_path="",
            )

        # Modo offline controlado
        assert self.offline_csv_path is not None
        sha256, size_bytes = _compute_file_sha256(self.offline_csv_path)
        artifact_path = str(self.offline_csv_path)
        if self.artifact_storage_dir is not None:
            preserved = self._preserve_artifact_and_sidecar(
                staged_file=self.offline_csv_path,
                sha256=sha256,
                metadata=metadata,
                original_url=metadata.canonical_url,
                final_url=metadata.canonical_url,
                size_bytes=size_bytes,
                http_status=None,
                content_type="text/csv",
                errors=[],
            )
            artifact_path = str(preserved)

        return CollectedArtifact(
            metadata=metadata,
            raw_bytes=b"",
            sha256=sha256,
            not_modified=False,
            http_status=None,
            content_type="text/csv",
            original_url=metadata.canonical_url,
            final_url=metadata.canonical_url,
            size_bytes=size_bytes,
            artifact_path=artifact_path,
        )

    @staticmethod
    def _open_csv_text_stream(artifact: CollectedArtifact) -> io.TextIOBase:
        """Abre el CSV validando codificacion UTF-8 / UTF-8-SIG de forma estricta."""
        if artifact.artifact_path:
            path = Path(artifact.artifact_path)
            if path.stat().st_size == 0:
                return io.StringIO("")
            # Validacion de codificacion streaming antes de procesar
            with path.open("r", encoding="utf-8-sig", newline="") as check_handle:
                while check_handle.read(65536):
                    pass
            return path.open("r", encoding="utf-8-sig", newline="")

        if not artifact.raw_bytes:
            return io.StringIO("")
        decoded = artifact.raw_bytes.decode("utf-8-sig")
        return io.StringIO(decoded, newline="")

    def parse_to_staging(
        self, artifact: CollectedArtifact
    ) -> tuple[list[dict[str, Any]], list[ConnectorIssue], str | None]:
        if artifact.not_modified:
            return [], [], None

        if artifact.artifact_path:
            file_size = Path(artifact.artifact_path).stat().st_size
            if file_size == 0:
                issue = ConnectorIssue(
                    entity_type="Establishment",
                    entity_id=artifact.metadata.resource_identifier,
                    issue_code="EMPTY_FILE",
                    severity="CRITICA",
                    description="El archivo CSV de RENIPRESS esta vacio.",
                    is_blocking_error=True,
                )
                return [], [issue], "Archivo CSV vacio."
        elif not artifact.raw_bytes.strip():
            issue = ConnectorIssue(
                entity_type="Establishment",
                entity_id=artifact.metadata.resource_identifier,
                issue_code="EMPTY_FILE",
                severity="CRITICA",
                description="El archivo CSV de RENIPRESS esta vacio.",
                is_blocking_error=True,
            )
            return [], [issue], "Archivo CSV vacio."

        try:
            stream = self._open_csv_text_stream(artifact)
        except UnicodeDecodeError as exc:
            issue = ConnectorIssue(
                entity_type="Establishment",
                entity_id=artifact.metadata.resource_identifier,
                issue_code="INVALID_ENCODING",
                severity="CRITICA",
                description=f"Codificacion UTF-8/UTF-8-SIG invalida en CSV RENIPRESS: {exc}",
                is_blocking_error=True,
            )
            return [], [issue], f"Codificacion invalida: {exc}"

        parse_issues: list[ConnectorIssue] = []
        parsed_rows: list[dict[str, Any]] = []
        malformed_rows = 0

        try:
            reader = csv.DictReader(stream, delimiter=";")
            raw_fieldnames = reader.fieldnames
            if not raw_fieldnames:
                issue = ConnectorIssue(
                    entity_type="Establishment",
                    entity_id=artifact.metadata.resource_identifier,
                    issue_code="INVALID_CSV_HEADER",
                    severity="CRITICA",
                    description="CSV RENIPRESS sin cabecera.",
                    is_blocking_error=True,
                )
                return [], [issue], "CSV sin cabecera."

            header = [col.lstrip("\ufeff").strip() for col in raw_fieldnames]
            header_set = set(header)

            if len(header) == 1 and "," in header[0]:
                issue = ConnectorIssue(
                    entity_type="Establishment",
                    entity_id=artifact.metadata.resource_identifier,
                    issue_code="INVALID_CSV_DELIMITER",
                    severity="CRITICA",
                    description="Separador inesperado (se esperaba ';' en CSV RENIPRESS oficial).",
                    is_blocking_error=True,
                )
                return [], [issue], "Separador CSV invalido (se esperaba ';')."

            missing_required = [col for col in REQUIRED_CSV_COLUMNS if col not in header_set]
            if missing_required:
                issue = ConnectorIssue(
                    entity_type="Establishment",
                    entity_id=artifact.metadata.resource_identifier,
                    issue_code="MISSING_REQUIRED_COLUMNS",
                    severity="CRITICA",
                    description=f"Faltan columnas obligatorias en CSV RENIPRESS: {missing_required}",
                    is_blocking_error=True,
                )
                return [], [issue], f"Columnas obligatorias ausentes: {missing_required}"

            unexpected_columns = sorted(col for col in header_set if col not in ALL_KNOWN_CSV_COLUMNS)
            if unexpected_columns:
                parse_issues.append(
                    ConnectorIssue(
                        entity_type="Establishment",
                        entity_id=artifact.metadata.resource_identifier,
                        issue_code="UNEXPECTED_CSV_COLUMNS",
                        severity="MEDIA",
                        description=(
                            f"Columnas adicionales no registradas en el esquema base RENIPRESS: "
                            f"{unexpected_columns}. Se ignoran en el mapeo sin abortar."
                        ),
                        is_blocking_error=False,
                    )
                )

            allowed_payload_cols = set(REQUIRED_CSV_COLUMNS) | set(OPTIONAL_CSV_COLUMNS)
            reader.fieldnames = header

            for line_num, row in enumerate(reader, start=2):
                # Saltar lineas completamente en blanco al final de archivo
                if all((v is None or str(v).strip() == "") for k, v in row.items() if k is not None) and None not in row:
                    continue

                if None in row or any(row.get(col) is None for col in REQUIRED_CSV_COLUMNS):
                    malformed_rows += 1
                    row_id = str(row.get("COD_IPRESS") or f"line-{line_num}").strip()
                    parse_issues.append(
                        ConnectorIssue(
                            entity_type="Establishment",
                            entity_id=row_id,
                            issue_code="MALFORMED_CSV_ROW",
                            severity="ALTA",
                            description=(
                                f"Linea {line_num} malformada en CSV RENIPRESS "
                                f"(numero de columnas inconsistente con la cabecera)."
                            ),
                            is_blocking_error=True,
                        )
                    )
                    continue

                # Excluir explicitamente IMAGEN_1..3 y FE_ACT_IMAGEN_1..3 (ADR-09 / politica legal)
                sanitized_row = {
                    col: str(row.get(col, "") if row.get(col) is not None else "")
                    for col in allowed_payload_cols
                    if col in header_set
                }
                parsed_rows.append(sanitized_row)
        except csv.Error as exc:
            issue = ConnectorIssue(
                entity_type="Establishment",
                entity_id=artifact.metadata.resource_identifier,
                issue_code="CSV_PARSE_ERROR",
                severity="CRITICA",
                description=f"Error sintactico al procesar CSV RENIPRESS: {exc}",
                is_blocking_error=True,
            )
            return [], [issue], f"Error sintactico CSV: {exc}"
        finally:
            stream.close()

        self._last_summary = {
            "malformed_rows": malformed_rows,
            "excluded_image_columns_stripped": sorted(EXCLUDED_IMAGE_COLUMNS),
        }
        return parsed_rows, parse_issues, None

    def validate(
        self,
        artifact: CollectedArtifact,
        raw_rows: list[dict[str, Any]],
        parse_issues: list[ConnectorIssue],
        fatal_parse_error: str | None,
    ) -> ValidationResult:
        malformed_from_parse = sum(1 for i in parse_issues if i.issue_code == "MALFORMED_CSV_ROW")
        result = ValidationResult(
            issues=list(parse_issues),
            records_seen=len(raw_rows) + malformed_from_parse,
            errors_count=sum(1 for i in parse_issues if i.is_blocking_error),
            warnings_count=sum(1 for i in parse_issues if not i.is_blocking_error),
            fatal_file_error=fatal_parse_error,
        )
        if artifact.not_modified or fatal_parse_error:
            return result

        resource_version = str(
            artifact.metadata.extra.get("distribution_resource_id")
            or artifact.metadata.extra.get("distribution_title")
            or artifact.metadata.resource_identifier
        )

        seen_cod_ipress: set[str] = set()
        duplicate_cod_ipress_count = 0
        status_counts: Counter[str] = Counter()
        spatial_counts: Counter[str] = Counter()
        placeholder_phone_count = 0
        coord_groups: dict[tuple[str, str], list[StagingRecord]] = defaultdict(list)

        for index, raw_row in enumerate(raw_rows, start=1):
            # Asegurar que nunca entren columnas de imagen incluso en reprocesamiento
            clean_row = {
                k: v for k, v in raw_row.items() if k not in EXCLUDED_IMAGE_COLUMNS
            }
            raw_id = str(clean_row.get("COD_IPRESS") or "").strip()
            entity_id = raw_id or f"row-{index}"

            try:
                validated = RenipressEstablishmentRow.model_validate(clean_row)
            except PydanticValidationError as exc:
                result.errors_count += 1
                first_err = exc.errors()[0]
                loc = ".".join(str(part) for part in first_err.get("loc", ()))
                result.issues.append(
                    ConnectorIssue(
                        entity_type="Establishment",
                        entity_id=entity_id,
                        issue_code="SCHEMA_VALIDATION_ERROR",
                        severity="ALTA",
                        description=f"Fila {index} invalida ({loc}): {first_err['msg']}",
                        is_blocking_error=True,
                    )
                )
                continue

            cod_ipress = validated.cod_ipress_normalized
            if cod_ipress in seen_cod_ipress:
                duplicate_cod_ipress_count += 1
                result.errors_count += 1
                result.issues.append(
                    ConnectorIssue(
                        entity_type="Establishment",
                        entity_id=cod_ipress,
                        issue_code="DUPLICATE_COD_IPRESS",
                        severity="ALTA",
                        description=(
                            f"COD_IPRESS duplicado en el mismo corte RENIPRESS: {cod_ipress}. "
                            f"No se fusiona ni sobrescribe automaticamente."
                        ),
                        is_blocking_error=True,
                    )
                )
                continue
            seen_cod_ipress.add(cod_ipress)

            normalized, warnings = validated.to_normalized_staging_payload(
                source_code=artifact.metadata.source_code,
                resource_version=resource_version,
            )
            for code, sev, desc in warnings:
                result.warnings_count += 1
                result.issues.append(
                    ConnectorIssue(
                        entity_type="Establishment",
                        entity_id=cod_ipress,
                        issue_code=code,
                        severity=sev,
                        description=desc,
                        is_blocking_error=False,
                    )
                )

            status_counts[normalized["operational_status"]] += 1
            if normalized["phone_is_placeholder"]:
                placeholder_phone_count += 1

            canonical_payload = json.dumps(
                clean_row, sort_keys=True, ensure_ascii=False
            ).encode("utf-8")
            record = StagingRecord(
                entity_type="Establishment",
                external_record_id=cod_ipress,
                source_url=artifact.metadata.canonical_url,
                payload_sha256=compute_sha256(canonical_payload),
                raw_payload=clean_row,
                normalized_data=normalized,
            )
            result.valid_records.append(record)

            coords = normalized["coordinates"]
            if coords["confidence_state"] == "DECLARADA_EN_PERU":
                coord_key = rounded_coordinate_key(
                    Decimal(coords["parsed_lat"]),
                    Decimal(coords["parsed_lon"]),
                )
                coord_groups[coord_key].append(record)

        # Regla de lote: >5% de coordenadas parseables fuera del bbox de Peru bloquea el lote
        parsed_coord_records = [
            rec
            for rec in result.valid_records
            if rec.normalized_data["coordinates"].get("parsed_lat") is not None
            and rec.normalized_data["coordinates"].get("parsed_lon") is not None
            and rec.normalized_data["coordinates"]["confidence_state"] != "COORDENADA_INVALIDA"
        ]
        out_of_peru_records = [
            rec
            for rec in parsed_coord_records
            if rec.normalized_data["coordinates"]["confidence_state"] == "FUERA_DE_PERU"
        ]
        if (
            len(parsed_coord_records) >= EXCESSIVE_OUT_OF_PERU_MIN_SAMPLES
            and (len(out_of_peru_records) / len(parsed_coord_records)) > EXCESSIVE_OUT_OF_PERU_RATIO
        ):
            pct = (len(out_of_peru_records) / len(parsed_coord_records)) * 100.0
            result.errors_count += 1
            result.issues.append(
                ConnectorIssue(
                    entity_type="IngestionRun",
                    entity_id=artifact.metadata.resource_identifier,
                    issue_code="EXCESSIVE_OUT_OF_PERU_COORDINATES",
                    severity="CRITICA",
                    description=(
                        f"{len(out_of_peru_records)}/{len(parsed_coord_records)} ({pct:.2f}%) "
                        f"coordenadas caen fuera del bounding box de Peru (>5%); posible "
                        f"inversion masiva de columnas en el corte RENIPRESS."
                    ),
                    is_blocking_error=True,
                )
            )

        # Deteccion determinista de clusteres de coordenadas redondeadas a 6 decimales (ADR-04 / F4-02)
        multi_ubigeo_clusters = 0
        same_ubigeo_clusters = 0
        same_ubigeo_pair_diff_addr = 0
        for (lat_str, lon_str), members in coord_groups.items():
            if len(members) < 2:
                continue
            cluster_id = compute_cluster_id(lat_str, lon_str)
            distinct_ubigeos = {m.normalized_data["ubigeo"] for m in members}
            crosses_ubigeo = len(distinct_ubigeos) > 1
            if crosses_ubigeo:
                multi_ubigeo_clusters += 1
                for rec in members:
                    coords = rec.normalized_data["coordinates"]
                    coords["confidence_state"] = "INCONSISTENCIA_TERRITORIAL"
                    coords["cluster_id"] = cluster_id
                    coords["crosses_ubigeo"] = True
                    coords["cluster_size"] = len(members)
                    coords["is_mappable"] = False
                result.warnings_count += 1
                result.issues.append(
                    ConnectorIssue(
                        entity_type="GeographicLocation",
                        entity_id=cluster_id,
                        issue_code="COORDINATE_CLUSTER_MULTI_UBIGEO",
                        severity="ALTA",
                        description=(
                            f"Cluster espacial {cluster_id} de {len(members)} IPRESS compartiendo "
                            f"({lat_str}, {lon_str}) en {len(distinct_ubigeos)} UBIGEOs distintos "
                            f"({sorted(distinct_ubigeos)[:5]}); marcado INCONSISTENCIA_TERRITORIAL."
                        ),
                        is_blocking_error=False,
                    )
                )
            elif len(members) >= 3:
                same_ubigeo_clusters += 1
                for rec in members:
                    coords = rec.normalized_data["coordinates"]
                    coords["cluster_id"] = cluster_id
                    coords["crosses_ubigeo"] = False
                    coords["cluster_size"] = len(members)
                    coords["is_mappable"] = False
                result.warnings_count += 1
                result.issues.append(
                    ConnectorIssue(
                        entity_type="GeographicLocation",
                        entity_id=cluster_id,
                        issue_code="COORDINATE_CLUSTER_SAME_UBIGEO",
                        severity="MEDIA",
                        description=(
                            f"Cluster {cluster_id} de {len(members)} IPRESS con coordenada repetida "
                            f"({lat_str}, {lon_str}) en UBIGEO {next(iter(distinct_ubigeos))}; "
                            f"is_mappable=False hasta verificacion."
                        ),
                        is_blocking_error=False,
                    )
                )
            else:
                # Par en el mismo UBIGEO: registrar cluster_id; advertir solo si difieren direcciones
                for rec in members:
                    coords = rec.normalized_data["coordinates"]
                    coords["cluster_id"] = cluster_id
                    coords["crosses_ubigeo"] = False
                    coords["cluster_size"] = len(members)
                    coords["is_mappable"] = False
                distinct_addrs = {
                    m.normalized_data.get("address_normalized", "").upper()
                    for m in members
                    if m.normalized_data.get("address_normalized", "").strip()
                }
                if len(distinct_addrs) > 1:
                    same_ubigeo_pair_diff_addr += 1
                    result.warnings_count += 1
                    result.issues.append(
                        ConnectorIssue(
                            entity_type="GeographicLocation",
                            entity_id=cluster_id,
                            issue_code="DUPLICATE_COORDINATE_DIFFERENT_ADDRESS",
                            severity="BAJA",
                            description=(
                                f"Par {cluster_id} de 2 IPRESS con coordenada repetida ({lat_str}, {lon_str}) "
                                f"en UBIGEO {next(iter(distinct_ubigeos))} pero direcciones distintas "
                                f"(no se asumen duplicados; requiere revision)."
                            ),
                            is_blocking_error=False,
                        )
                    )

        for rec in result.valid_records:
            spatial_counts[rec.normalized_data["coordinates"]["confidence_state"]] += 1

        self._last_summary = {
            **self._last_summary,
            "duplicate_cod_ipress_count": duplicate_cod_ipress_count,
            "operational_status_counts": dict(status_counts),
            "spatial_confidence_counts": dict(spatial_counts),
            "placeholder_phone_count": placeholder_phone_count,
            "multi_ubigeo_clusters": multi_ubigeo_clusters,
            "same_ubigeo_clusters_ge3": same_ubigeo_clusters,
            "same_ubigeo_pair_diff_addr": same_ubigeo_pair_diff_addr,
            "ign_polygon_validation": "DEFERRED_TO_F4_03",
            "auto_published": False,
        }
        return result

    def emit_run_report(
        self, artifact: CollectedArtifact, validation: ValidationResult
    ) -> RunReport:
        base = super().emit_run_report(artifact, validation)
        details = {
            "original_url": artifact.original_url or artifact.metadata.canonical_url,
            "final_url": artifact.final_url or artifact.metadata.canonical_url,
            "http_status": artifact.http_status,
            "content_type": artifact.content_type,
            "size_bytes": artifact.size_bytes,
            "artifact_path": artifact.artifact_path,
            "source_published_at": (
                artifact.metadata.source_published_at.isoformat()
                if artifact.metadata.source_published_at is not None
                else None
            ),
            "distribution_title": artifact.metadata.extra.get("distribution_title", ""),
            "distribution_resource_id": artifact.metadata.extra.get("distribution_resource_id", ""),
            "license": artifact.metadata.extra.get("license", {}),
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
