"""Esquemas Pydantic de validacion estricta para registros sinteticos de staging.

Cumple ADR-09 y security-privacy-model.md (validacion estricta de entradas,
esquemas de URL seguros y limites geograficos de Peru sin correccion automatica).
"""

from __future__ import annotations

import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator

from apps.validation.geo_quality import (
    ANOMALOUS_DEPT_DISTANCE_THRESHOLD_KM,
    PERU_LAT_MAX,
    PERU_LAT_MIN,
    PERU_LON_MAX,
    PERU_LON_MIN,
    distance_to_declared_department_km,
    evaluate_address_completeness,
    is_low_precision_coordinate,
    is_suspected_lat_lon_swap,
    is_within_peru_bbox,
)

PLACEHOLDER_PHONES = {"NO TIENE", "ACTUALIZAR", "0", "S/N", "000-000000", "-", "--", ""}

RENIPRESS_PUBLIC_INSTITUTIONS = frozenset(
    {
        "MINSA",
        "GOBIERNO REGIONAL",
        "ESSALUD",
        "SANIDAD DEL EJERCITO",
        "SANIDAD DEL EJERCITO DEL PERU",
        "SANIDAD PNP",
        "SANIDAD DE LA POLICIA NACIONAL DEL PERU",
        "SANIDAD MARINA",
        "SANIDAD DE LA MARINA DE GUERRA DEL PERU",
        "SANIDAD FAP",
        "SANIDAD DE LA FUERZA AEREA DEL PERU",
        "MUNICIPALIDAD PROVINCIAL",
        "MUNICIPALIDAD DISTRITAL",
        "INPE",
    }
)


def _collapse_spaces(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def _strip_float_suffix(value: str) -> str:
    """Normaliza codigos numericos serializados con '.0' en RENIPRESS (ej. '25.0' -> '25')."""
    cleaned = value.strip()
    if re.fullmatch(r"\d+\.0+", cleaned):
        return cleaned.split(".", 1)[0]
    return cleaned


def _parse_optional_decimal(raw_value: str) -> tuple[Decimal | None, bool]:
    """Parsea un valor decimal sin inventar ni corregir silenciosamente."""
    cleaned = raw_value.strip()
    if cleaned in ("", "NULL", "null", "None", "NA", "N/A"):
        return None, False
    try:
        dec = Decimal(cleaned)
        if not dec.is_finite():
            return None, True
        return dec, False
    except (InvalidOperation, ValueError):
        return None, True


def _parse_renipress_date(raw_value: str) -> tuple[date | None, bool]:
    """Parsea INICIO_ACTIVIDAD del CSV real ('YYYY-MM-DD HH:MM:SS' o 'YYYY-MM-DD' / 'DD/MM/YYYY')."""
    cleaned = raw_value.strip()
    if not cleaned or cleaned.upper() in {"NULL", "NONE", "NA", "N/A"}:
        return None, False
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(cleaned, fmt).date(), False
        except ValueError:
            continue
    return None, True


def normalize_renipress_operational_status(raw_status: str) -> str | None:
    """Mapea ESTADO oficial de RENIPRESS a Establishment.OperationalStatus sin perder el original."""
    upper = _collapse_spaces(raw_status).upper()
    if upper == "ACTIVO":
        return "ACTIVO"
    if upper.startswith("CIERRE TEMPORAL"):
        return "CIERRE_TEMPORAL"
    if upper.startswith("BAJA PROVISIONAL"):
        return "BAJA_PROVISIONAL"
    if upper.startswith("BAJA DEFINITIVA"):
        return "BAJA_DEFINITIVA"
    return None


def map_renipress_sector_type(raw_institution: str) -> tuple[str, bool]:
    """Clasifica INSTITUCION de RENIPRESS en PUBLICO/PRIVADO/MIXTO. Retorna (sector, is_known)."""
    upper = _collapse_spaces(raw_institution).upper()
    if upper == "PRIVADO":
        return "PRIVADO", True
    if upper in RENIPRESS_PUBLIC_INSTITUTIONS:
        return "PUBLICO", True
    if upper == "MIXTO":
        return "MIXTO", True
    if upper == "OTRO":
        return "MIXTO", False
    return "MIXTO", False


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


class RenipressEstablishmentRow(BaseModel):
    """Contrato Pydantic estricto para una fila real del CSV oficial de RENIPRESS (SRC-01).

    Invariantes (ADR-04 / ADR-06 / ADR-09 / source-inventory.md):
    - Conserva todos los valores originales junto con los valores normalizados.
    - NO incluye columnas de imagenes (IMAGEN_1..3 / FE_ACT_IMAGEN_1..3).
    - Respeta el mapeo real verificado del CSV: NORTE = Latitud WGS84, ESTE = Longitud WGS84
      (documentando la inversion historica del PDF 'Diccionario de datos RENIPRESS.pdf').
    - NUNCA intercambia silenciosamente latitud y longitud ni inventa valores ausentes.
    - NUNCA marca ubicaciones como verificadas (validacion poligonal IGN diferida a F4).
    """

    model_config = ConfigDict(extra="forbid")

    COD_IPRESS: str = Field(min_length=1, max_length=16)
    NOMBRE: str = Field(min_length=1, max_length=500)
    INSTITUCION: str = Field(min_length=1, max_length=255)
    CLASIFICACION: str = Field(default="", max_length=512)
    TIPO_ESTABLECIMIENTO: str = Field(default="", max_length=255)
    DEPARTAMENTO: str = Field(min_length=1, max_length=160)
    PROVINCIA: str = Field(min_length=1, max_length=160)
    DISTRITO: str = Field(min_length=1, max_length=160)
    UBIGEO: str = Field(min_length=1, max_length=16)
    DIRECCION: str = Field(default="", max_length=1000)
    CO_DISA: str = Field(default="", max_length=64)
    COD_RED: str = Field(default="", max_length=64)
    COD_MICRORRED: str = Field(default="", max_length=64)
    DISA: str = Field(default="", max_length=255)
    RED: str = Field(default="", max_length=255)
    MICRORED: str = Field(default="", max_length=255)
    COD_UE: str = Field(default="", max_length=64)
    UNIDAD_EJECUTORA: str = Field(default="", max_length=255)
    CATEGORIA: str = Field(default="", max_length=64)
    TELEFONO: str = Field(default="", max_length=255)
    HORARIO: str = Field(default="", max_length=500)
    INICIO_ACTIVIDAD: str = Field(default="", max_length=64)
    ESTADO: str = Field(min_length=1, max_length=128)
    NORTE: str = Field(default="", max_length=64)
    ESTE: str = Field(default="", max_length=64)

    @field_validator("COD_IPRESS")
    @classmethod
    def validate_cod_ipress(cls, value: str) -> str:
        cleaned = value.strip()
        if not re.fullmatch(r"\d{8}", cleaned):
            raise ValueError(
                f"COD_IPRESS invalido ({value!r}): se requieren exactamente 8 digitos con ceros a la izquierda."
            )
        return value

    @field_validator("NOMBRE")
    @classmethod
    def validate_nombre(cls, value: str) -> str:
        if len(_collapse_spaces(value)) < 2:
            raise ValueError("NOMBRE debe tener al menos 2 caracteres utiles.")
        return value

    @field_validator("INSTITUCION", "DEPARTAMENTO", "PROVINCIA", "DISTRITO")
    @classmethod
    def validate_non_empty_text(cls, value: str) -> str:
        if not _collapse_spaces(value):
            raise ValueError("Campo obligatorio vacio tras normalizar espacios.")
        return value

    @field_validator("UBIGEO")
    @classmethod
    def validate_ubigeo(cls, value: str) -> str:
        cleaned = value.strip()
        if not re.fullmatch(r"\d{6}", cleaned):
            raise ValueError(f"UBIGEO invalido ({value!r}): debe contener exactamente 6 digitos.")
        dept_prefix = int(cleaned[:2])
        if not (1 <= dept_prefix <= 25):
            raise ValueError(
                f"UBIGEO con prefijo departamental fuera de rango oficial Peru (01-25): {cleaned}"
            )
        return value

    @field_validator("ESTADO")
    @classmethod
    def validate_estado(cls, value: str) -> str:
        if normalize_renipress_operational_status(value) is None:
            raise ValueError(f"ESTADO de actividad RENIPRESS no reconocido: {value!r}")
        return value

    @property
    def cod_ipress_normalized(self) -> str:
        return self.COD_IPRESS.strip()

    @property
    def ubigeo_normalized(self) -> str:
        return self.UBIGEO.strip()

    @property
    def operational_status_normalized(self) -> str:
        mapped = normalize_renipress_operational_status(self.ESTADO)
        assert mapped is not None
        return mapped

    @property
    def phone_is_placeholder(self) -> bool:
        cleaned = _collapse_spaces(self.TELEFONO).upper()
        return cleaned in PLACEHOLDER_PHONES

    def evaluate_coordinates(self) -> dict[str, Any]:
        """Evalua NORTE (latitud) y ESTE (longitud) sin intercambiar ni marcar como verificado."""
        norte_dec, norte_err = _parse_optional_decimal(self.NORTE)
        este_dec, este_err = _parse_optional_decimal(self.ESTE)
        issues: list[tuple[str, str, str]] = []

        if norte_err or este_err:
            issues.append(
                (
                    "COORDENADA_INVALIDA",
                    "ALTA",
                    f"Registro {self.cod_ipress_normalized} con coordenada no numerica "
                    f"(NORTE={self.NORTE!r}, ESTE={self.ESTE!r}); is_mappable=False.",
                )
            )
            return {
                "raw_norte_lat": self.NORTE,
                "raw_este_lon": self.ESTE,
                "parsed_lat": None,
                "parsed_lon": None,
                "confidence_state": "COORDENADA_INVALIDA",
                "precision_level": "NINGUNA",
                "is_mappable": False,
                "geo_verified": False,
                "ign_polygon_validated": False,
                "issues": issues,
            }

        if norte_dec is None or este_dec is None:
            issues.append(
                (
                    "SIN_COORDENADAS",
                    "MEDIA",
                    f"Registro {self.cod_ipress_normalized} sin coordenadas completas "
                    f"(NORTE={self.NORTE!r}, ESTE={self.ESTE!r}); is_mappable=False.",
                )
            )
            return {
                "raw_norte_lat": self.NORTE,
                "raw_este_lon": self.ESTE,
                "parsed_lat": None,
                "parsed_lon": None,
                "confidence_state": "SIN_COORDENADAS",
                "precision_level": "NINGUNA",
                "is_mappable": False,
                "geo_verified": False,
                "ign_polygon_validated": False,
                "issues": issues,
            }

        if norte_dec == Decimal("0") and este_dec == Decimal("0"):
            issues.append(
                (
                    "COORDENADA_INVALIDA",
                    "ALTA",
                    f"Registro {self.cod_ipress_normalized} con coordenada nula (0, 0); is_mappable=False.",
                )
            )
            return {
                "raw_norte_lat": self.NORTE,
                "raw_este_lon": self.ESTE,
                "parsed_lat": str(norte_dec),
                "parsed_lon": str(este_dec),
                "confidence_state": "COORDENADA_INVALIDA",
                "precision_level": "NINGUNA",
                "is_mappable": False,
                "geo_verified": False,
                "ign_polygon_validated": False,
                "issues": issues,
            }

        if not is_within_peru_bbox(norte_dec, este_dec):
            issues.append(
                (
                    "FUERA_DE_PERU",
                    "CRITICA",
                    f"Registro {self.cod_ipress_normalized} fuera del bounding box de Peru "
                    f"(NORTE/lat={norte_dec}, ESTE/lon={este_dec}); no se invierte ni corrige silenciosamente.",
                )
            )
            if is_suspected_lat_lon_swap(norte_dec, este_dec):
                issues.append(
                    (
                        "SUSPECTED_LAT_LON_SWAP",
                        "ALTA",
                        f"Posible inversion latitud/longitud en registro {self.cod_ipress_normalized} "
                        f"(NORTE={norte_dec}, ESTE={este_dec}); requiere revision humana sin autocoreccion.",
                    )
                )
            return {
                "raw_norte_lat": self.NORTE,
                "raw_este_lon": self.ESTE,
                "parsed_lat": str(norte_dec),
                "parsed_lon": str(este_dec),
                "confidence_state": "FUERA_DE_PERU",
                "precision_level": "NINGUNA",
                "distance_to_declared_dept_km": None,
                "is_mappable": False,
                "geo_verified": False,
                "ign_polygon_validated": False,
                "issues": issues,
            }

        if is_low_precision_coordinate(self.NORTE, self.ESTE):
            issues.append(
                (
                    "LOW_COORDINATE_PRECISION",
                    "ALTA",
                    f"Registro {self.cod_ipress_normalized} con precision insuficiente "
                    f"(<=2 decimales: NORTE={self.NORTE!r}, ESTE={self.ESTE!r}); "
                    f"conservado valor original, is_mappable=False.",
                )
            )
            return {
                "raw_norte_lat": self.NORTE,
                "raw_este_lon": self.ESTE,
                "parsed_lat": str(norte_dec),
                "parsed_lon": str(este_dec),
                "confidence_state": "COORDENADA_INVALIDA",
                "precision_level": "NINGUNA",
                "distance_to_declared_dept_km": None,
                "is_mappable": False,
                "geo_verified": False,
                "ign_polygon_validated": False,
                "issues": issues,
            }

        dept_dist_km = distance_to_declared_department_km(
            norte_dec, este_dec, self.ubigeo_normalized
        )
        if dept_dist_km is not None and dept_dist_km > ANOMALOUS_DEPT_DISTANCE_THRESHOLD_KM:
            issues.append(
                (
                    "ANOMALOUS_DEPT_DISTANCE_GT_500KM",
                    "ALTA",
                    f"Anomalia territorial (requiere revision humana, no prueba automatica): "
                    f"registro {self.cod_ipress_normalized} (UBIGEO {self.ubigeo_normalized}) "
                    f"a {dept_dist_km} km (>500 km) de su departamento declarado; is_mappable=False.",
                )
            )

        return {
            "raw_norte_lat": self.NORTE,
            "raw_este_lon": self.ESTE,
            "parsed_lat": str(norte_dec),
            "parsed_lon": str(este_dec),
            "confidence_state": "DECLARADA_EN_PERU",
            "precision_level": "APROXIMADA",
            "distance_to_declared_dept_km": str(dept_dist_km) if dept_dist_km is not None else None,
            "is_mappable": False,  # Politica F4-02: DECLARADA_EN_PERU nunca es mapeable
            "geo_verified": False,
            "ign_polygon_validated": False,
            "issues": issues,
        }

    def to_normalized_staging_payload(
        self,
        *,
        source_code: str,
        resource_version: str,
    ) -> tuple[dict[str, Any], list[tuple[str, str, str]]]:
        """Genera normalizacion no destructiva + incidencias de calidad no bloqueantes."""
        warnings: list[tuple[str, str, str]] = []
        sector_type, known_institution = map_renipress_sector_type(self.INSTITUCION)
        if not known_institution:
            warnings.append(
                (
                    "INSTITUTION_SECTOR_UNMAPPED",
                    "BAJA",
                    f"INSTITUCION {self.INSTITUCION!r} mapeada conservadoramente a sector MIXTO.",
                )
            )

        if not _collapse_spaces(self.CLASIFICACION) or not _collapse_spaces(self.TIPO_ESTABLECIMIENTO):
            warnings.append(
                (
                    "MISSING_ESTABLISHMENT_TYPE",
                    "MEDIA",
                    f"Registro {self.cod_ipress_normalized} sin CLASIFICACION o TIPO_ESTABLECIMIENTO.",
                )
            )

        activity_date, date_err = _parse_renipress_date(self.INICIO_ACTIVIDAD)
        if date_err:
            warnings.append(
                (
                    "INVALID_ACTIVITY_START_DATE",
                    "MEDIA",
                    f"INICIO_ACTIVIDAD no interpretable ({self.INICIO_ACTIVIDAD!r}); conservado valor crudo sin inventar fecha.",
                )
            )

        geo = self.evaluate_coordinates()
        warnings.extend(geo["issues"])

        addr_warning = evaluate_address_completeness(self.DIRECCION)
        if addr_warning is not None:
            warnings.append(addr_warning)

        category_clean = _collapse_spaces(self.CATEGORIA)
        category_normalized = (
            "SIN_CATEGORIA" if category_clean in {"", "0"} else category_clean.upper()
        )
        phone_normalized = "" if self.phone_is_placeholder else _collapse_spaces(self.TELEFONO)

        normalized = {
            "source_code": source_code,
            "resource_version": resource_version,
            "cod_ipress_raw": self.COD_IPRESS,
            "cod_ipress": self.cod_ipress_normalized,
            "name_raw": self.NOMBRE,
            "name_normalized": _collapse_spaces(self.NOMBRE),
            "institution_raw": self.INSTITUCION,
            "institution_normalized": _collapse_spaces(self.INSTITUCION).upper(),
            "sector_type": sector_type,
            "classification_raw": self.CLASIFICACION,
            "classification_normalized": _collapse_spaces(self.CLASIFICACION),
            "facility_type_raw": self.TIPO_ESTABLECIMIENTO,
            "facility_type_normalized": _collapse_spaces(self.TIPO_ESTABLECIMIENTO),
            "category_raw": self.CATEGORIA,
            "category_normalized": category_normalized,
            "ubigeo_raw": self.UBIGEO,
            "ubigeo": self.ubigeo_normalized,
            "department_raw": self.DEPARTAMENTO,
            "department_normalized": _collapse_spaces(self.DEPARTAMENTO).upper(),
            "province_raw": self.PROVINCIA,
            "province_normalized": _collapse_spaces(self.PROVINCIA).upper(),
            "district_raw": self.DISTRITO,
            "district_normalized": _collapse_spaces(self.DISTRITO).upper(),
            "address_raw": self.DIRECCION,
            "address_normalized": _collapse_spaces(self.DIRECCION),
            "co_disa_raw": self.CO_DISA,
            "co_disa_normalized": _strip_float_suffix(self.CO_DISA),
            "cod_red_raw": self.COD_RED,
            "cod_red_normalized": _strip_float_suffix(self.COD_RED),
            "cod_microrred_raw": self.COD_MICRORRED,
            "cod_microrred_normalized": _strip_float_suffix(self.COD_MICRORRED),
            "disa_raw": self.DISA,
            "disa_normalized": _collapse_spaces(self.DISA),
            "red_raw": self.RED,
            "red_normalized": _collapse_spaces(self.RED),
            "microred_raw": self.MICRORED,
            "microred_normalized": _collapse_spaces(self.MICRORED),
            "cod_ue_raw": self.COD_UE,
            "cod_ue_normalized": _strip_float_suffix(self.COD_UE),
            "unidad_ejecutora_raw": self.UNIDAD_EJECUTORA,
            "unidad_ejecutora_normalized": _collapse_spaces(self.UNIDAD_EJECUTORA),
            "phone_raw": self.TELEFONO,
            "phone_normalized": phone_normalized,
            "phone_is_placeholder": self.phone_is_placeholder,
            "schedule_raw": self.HORARIO,
            "schedule_normalized": _collapse_spaces(self.HORARIO),
            "activity_start_date_raw": self.INICIO_ACTIVIDAD,
            "activity_start_date": activity_date.isoformat() if activity_date else None,
            "operational_status_raw": self.ESTADO,
            "operational_status": self.operational_status_normalized,
            "editorial_status": "CAPTURADO_STAGING",
            "is_publicly_visible": False,
            "coordinates": {
                "raw_norte_lat": geo["raw_norte_lat"],
                "raw_este_lon": geo["raw_este_lon"],
                "parsed_lat": geo["parsed_lat"],
                "parsed_lon": geo["parsed_lon"],
                "confidence_state": geo["confidence_state"],
                "precision_level": geo["precision_level"],
                "distance_to_declared_dept_km": geo.get("distance_to_declared_dept_km"),
                "is_mappable": geo["is_mappable"],
                "geo_verified": geo["geo_verified"],
                "ign_polygon_validated": geo["ign_polygon_validated"],
            },
        }
        return normalized, warnings


GOB_PE_ALLOWED_HOSTS = frozenset({"www.gob.pe", "gob.pe"})
GOB_PE_PDF_ALLOWED_HOSTS = frozenset({"cdn.www.gob.pe", "www.gob.pe", "gob.pe"})

GOB_PE_NORM_TYPE_PREFIXES: tuple[tuple[str, str], ...] = (
    ("RESOLUCION MINISTERIAL", "RM"),
    ("RESOLUCIÓN MINISTERIAL", "RM"),
    ("RESOLUCION DIRECTORAL", "RD"),
    ("RESOLUCIÓN DIRECTORAL", "RD"),
    ("DECRETO SUPREMO", "DS"),
    ("DECRETO LEGISLATIVO", "DL"),
    ("LEY ", "LEY"),
    ("LEY N", "LEY"),
    ("DIRECTIVA", "DIRECTIVA"),
    ("NORMA TECNICA DE SALUD", "NTS"),
    ("NORMA TÉCNICA DE SALUD", "NTS"),
    ("GUIA TECNICA", "GUIA"),
    ("GUÍA TÉCNICA", "GUIA"),
)


def classify_gobpe_document_type(title: str) -> tuple[str, bool]:
    """Clasifica de forma conservadora el tipo normativo desde el titulo oficial.

    No interpreta contenido juridico; si el prefijo no corresponde a uno de los
    tipos canonicos del MVP, devuelve ('OTRO', False) para revision humana.
    """
    upper = _collapse_spaces(title).upper()
    for prefix, code in GOB_PE_NORM_TYPE_PREFIXES:
        if upper.startswith(prefix):
            return code, True
    return "OTRO", False


def _parse_gobpe_published_date(raw_value: str) -> tuple[date | None, bool]:
    """Parsea datetime ISO de etiquetas <time datetime='...'> de Gob.pe sin inventar fechas."""
    cleaned = raw_value.strip()
    if not cleaned:
        return None, False
    # Ejemplos reales observados: '2026-12-02 00:00:00 -0500' o '2026-12-02'
    date_prefix = cleaned[:10]
    try:
        return datetime.strptime(date_prefix, "%Y-%m-%d").date(), False
    except ValueError:
        return None, True


class GobPeMinsaNormRow(BaseModel):
    """Contrato Pydantic estricto para metadatos factuales de normas MINSA en Gob.pe (SRC-04).

    Reglas de gobernanza (ADR-09 / ADR-11 / legal-research.md):
    - Solo metadatos factuales y enlaces oficiales (METADATA_AND_LINK).
    - Nunca descarga ni redistribuye PDFs completos.
    - Nunca infiere vigencia juridica (validity_status siempre NO_VERIFICADA).
    - Nunca autopublica (publication_status siempre NO_PUBLICADO).
    """

    model_config = ConfigDict(extra="forbid")

    gobpe_numeric_id: str = Field(pattern=r"^\d+$", max_length=32)
    external_record_id: str = Field(min_length=3, max_length=128)
    title_raw: str = Field(min_length=5, max_length=500)
    official_url: str = Field(min_length=20, max_length=1000)
    pdf_url: str = Field(default="", max_length=1000)
    published_at_raw: str = Field(default="", max_length=64)
    summary_excerpt_raw: str = Field(default="", max_length=1000)

    @field_validator("title_raw")
    @classmethod
    def validate_title_non_empty(cls, value: str) -> str:
        if len(_collapse_spaces(value)) < 5:
            raise ValueError("title_raw debe tener al menos 5 caracteres utiles.")
        return value

    @field_validator("official_url")
    @classmethod
    def validate_official_gobpe_url(cls, value: str) -> str:
        from urllib.parse import urlparse

        parsed = urlparse(value.strip())
        host = parsed.netloc.lower().split(":")[0]
        if parsed.scheme.lower() != "https" or host not in GOB_PE_ALLOWED_HOSTS:
            raise ValueError(
                f"official_url debe usar HTTPS sobre dominio oficial gob.pe: {value!r}"
            )
        if "/institucion/minsa/normas-legales/" not in parsed.path:
            raise ValueError(
                f"official_url fuera de /institucion/minsa/normas-legales/: {value!r}"
            )
        return value.strip()

    @field_validator("pdf_url")
    @classmethod
    def validate_pdf_url_if_present(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            return ""
        from urllib.parse import urlparse

        parsed = urlparse(cleaned)
        host = parsed.netloc.lower().split(":")[0]
        if parsed.scheme.lower() != "https" or host not in GOB_PE_PDF_ALLOWED_HOSTS:
            raise ValueError(
                f"pdf_url debe usar HTTPS sobre cdn.www.gob.pe o gob.pe: {value!r}"
            )
        return cleaned

    def to_normalized_staging_payload(
        self,
        *,
        source_code: str,
        captured_from_url: str,
    ) -> tuple[dict[str, Any], list[tuple[str, str, str]]]:
        """Genera metadatos normalizados no destructivos + advertencias de completitud."""
        warnings: list[tuple[str, str, str]] = []
        title_norm = _collapse_spaces(self.title_raw)
        doc_type, known_type = classify_gobpe_document_type(title_norm)
        if not known_type:
            warnings.append(
                (
                    "UNMAPPED_DOCUMENT_TYPE",
                    "MEDIA",
                    f"Norma {self.external_record_id} ({title_norm[:80]}) sin prefijo canonico MVP; "
                    f"marcada como OTRO para clasificacion humana.",
                )
            )

        published_date, date_err = _parse_gobpe_published_date(self.published_at_raw)
        if date_err:
            warnings.append(
                (
                    "INVALID_PUBLISHED_DATE",
                    "MEDIA",
                    f"Norma {self.external_record_id} con fecha no interpretable ({self.published_at_raw!r}); "
                    f"no se inventa fecha.",
                )
            )
        elif published_date is None:
            warnings.append(
                (
                    "MISSING_PUBLISHED_DATE",
                    "BAJA",
                    f"Norma {self.external_record_id} sin etiqueta <time datetime> en el listado.",
                )
            )

        if not self.pdf_url:
            warnings.append(
                (
                    "MISSING_PDF_LINK",
                    "BAJA",
                    f"Norma {self.external_record_id} sin enlace PDF directo visible en tarjeta de listado.",
                )
            )

        normalized = {
            "source_code": source_code,
            "institution": "Ministerio de Salud (MINSA)",
            "captured_from_url": captured_from_url,
            "gobpe_numeric_id": self.gobpe_numeric_id,
            "external_record_id": self.external_record_id,
            "title_raw": self.title_raw,
            "title": title_norm,
            "norm_number": title_norm[:128],
            "document_type": doc_type,
            "official_url": self.official_url,
            "pdf_url": self.pdf_url,
            "pdf_downloaded": False,
            "published_at_raw": self.published_at_raw,
            "published_at": published_date.isoformat() if published_date else None,
            "summary_excerpt_raw": self.summary_excerpt_raw,
            "summary_excerpt": _collapse_spaces(self.summary_excerpt_raw)[:500],
            "redistribution_policy": "METADATA_AND_LINK",
            "legal_basis": "ART_9B_DL822",
            "processing_status": "ENCONTRADO",
            "review_status": "PENDIENTE_REVISION",
            "validity_status": "NO_VERIFICADA",
            "publication_status": "NO_PUBLICADO",
            "is_publicly_visible": False,
            "non_clinical_disclaimer_required": True,
        }
        return normalized, warnings
