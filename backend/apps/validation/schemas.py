"""Esquemas Pydantic de validacion estricta para registros sinteticos de staging.

Cumple ADR-09 y security-privacy-model.md (validacion estricta de entradas,
esquemas de URL seguros y limites geograficos de Peru sin correccion automatica).
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

PERU_LAT_MIN = Decimal("-18.5")
PERU_LAT_MAX = Decimal("0.1")
PERU_LON_MIN = Decimal("-81.5")
PERU_LON_MAX = Decimal("-68.5")

PLACEHOLDER_PHONES = {"NO TIENE", "ACTUALIZAR", "0", "S/N", "000-000000", ""}


class SyntheticEstablishmentRow(BaseModel):
    """Contrato de validacion para una fila sintetica de establecimiento."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    external_record_id: str = Field(min_length=1, max_length=128)
    cod_ipress: str = Field(pattern=r"^\d{8}$")
    name: str = Field(min_length=2, max_length=255)
    ubigeo: str = Field(pattern=r"^\d{6}$")
    operational_status: str = Field(
        pattern=r"^(ACTIVO|CIERRE_TEMPORAL|BAJA_PROVISIONAL|BAJA_DEFINITIVA)$"
    )
    category: str = Field(default="SIN_CATEGORIA", max_length=32)
    sector: str = Field(default="PUBLICO", pattern=r"^(PUBLICO|PRIVADO|MIXTO)$")
    norte_lat: Decimal | None = None
    este_lon: Decimal | None = None
    phone_raw: str = Field(default="", max_length=128)

    @field_validator("norte_lat", "este_lon", mode="before")
    @classmethod
    def empty_str_to_none(cls, value):
        if value in ("", None, "NULL", "null"):
            return None
        return value

    def evaluate_spatial_warnings(self) -> list[tuple[str, str, str]]:
        """Retorna incidencias deterministas sin modificar ni inventar coordenadas."""
        issues: list[tuple[str, str, str]] = []
        if self.norte_lat is None or self.este_lon is None:
            issues.append(
                (
                    "SIN_COORDENADAS",
                    "MEDIA",
                    f"Registro {self.cod_ipress} sin coordenadas oficiales; is_mappable=False.",
                )
            )
            return issues
        if self.norte_lat == Decimal("0") and self.este_lon == Decimal("0"):
            issues.append(
                (
                    "COORDENADA_INVALIDA",
                    "ALTA",
                    f"Registro {self.cod_ipress} con coordenada nula (0,0); is_mappable=False.",
                )
            )
            return issues
        if not (
            PERU_LAT_MIN <= self.norte_lat <= PERU_LAT_MAX
            and PERU_LON_MIN <= self.este_lon <= PERU_LON_MAX
        ):
            issues.append(
                (
                    "FUERA_DE_PERU",
                    "CRITICA",
                    f"Registro {self.cod_ipress} fuera del bounding box de Peru; is_mappable=False.",
                )
            )
        return issues

    @property
    def phone_is_placeholder(self) -> bool:
        cleaned = re.sub(r"\s+", " ", self.phone_raw.upper()).strip()
        return cleaned in PLACEHOLDER_PHONES


class SyntheticDocumentRow(BaseModel):
    """Contrato de validacion para una ficha sintetica de documento normativo."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    external_record_id: str = Field(min_length=1, max_length=128)
    norm_number: str = Field(min_length=2, max_length=128)
    title: str = Field(min_length=5, max_length=500)
    document_type: str = Field(pattern=r"^(LEY|DS|DL|RM|RD|DIRECTIVA|NTS|GUIA)$")
    official_url: str = Field(min_length=10, max_length=1000)
    published_at: date | None = None

    @field_validator("official_url")
    @classmethod
    def validate_safe_http_url(cls, value: str) -> str:
        lower = value.lower()
        if not (lower.startswith("https://") or lower.startswith("http://")):
            raise ValueError("official_url debe usar esquema http:// o https://.")
        return value
