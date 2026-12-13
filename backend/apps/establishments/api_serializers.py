"""Serializadores explicitos de lista blanca para la API de establecimientos (F4-04).

Reglas estrictas (ux-ui-and-api-contracts.md y F4-04 §6/§9):
- Prohibido serializar modelos completos automaticamente (nunca ModelSerializer con __all__).
- Nunca exponer: reviewer_user_id, notas de Review, raw_payload_json, factual_metadata_json,
  phone_raw cuando phone_is_placeholder=True, raw_norte_lat/raw_este_lon cuando is_mappable=False,
  detalles internos de ValidationIssue, registros inactivos o no publicables.
- Preservar ceros iniciales en cod_ipress (8 digitos) y ubigeo (6 digitos).
"""

from __future__ import annotations

from typing import Any

from rest_framework import serializers

from apps.establishments.models import Address, Establishment, GeographicLocation

NON_MAPPABLE_WARNING_MESSAGE = (
    "Este establecimiento esta activo en RENIPRESS, pero sus coordenadas oficiales "
    "no estan disponibles o no superaron la validacion territorial. Verifica la "
    "direccion antes de desplazarte."
)

NO_COVERAGE_WARNING_MESSAGE = (
    "Este establecimiento esta activo en RENIPRESS, pero su distrito (UBIGEO) no "
    "cuenta con cobertura poligonal en el corte territorial vigente del IGN. "
    "Verifica la direccion antes de desplazarte."
)

NON_CLINICAL_DISCLAIMER = (
    "SANVIA es una plataforma informativa independiente y no representa al MINSA ni a "
    "SUSALUD. No realiza diagnosticos ni garantiza disponibilidad en tiempo real de "
    "citas, horarios o vacunas. Ante dudas medicas o emergencias, comuniquese con la "
    "Linea 113 Salud o acuda al establecimiento de salud oficial mas cercano."
)

UNVERIFIED_CONTACT_WARNING = (
    "Dato proveniente del registro oficial sin validacion directa reciente; "
    "confirme disponibilidad antes de desplazarse."
)

DEFAULT_RENIPRESS_ATTRIBUTION = (
    "Fuente oficial: Registro Nacional de Instituciones Prestadoras de Servicios de "
    "Salud (RENIPRESS) — SUSALUD via Plataforma Nacional de Datos Abiertos (PNDA), "
    "bajo licencia ODC-By 1.0."
)

DEFAULT_KNOWN_LIMITATIONS: list[str] = [
    "Los datos reflejan el ultimo corte oficial aprobado y no garantizan disponibilidad en tiempo real.",
    "Los establecimientos sin coordenadas validadas territorialmente aparecen en la lista pero se excluyen del mapa.",
    "Los limites distritales referenciales IGN (escala 1:100 000, ODC-By 1.0) no sustituyen demarcacion legal.",
]


def _get_current_address(obj: Establishment) -> Address | None:
    prefetched = getattr(obj, "prefetched_current_addresses", None)
    if prefetched is not None:
        return prefetched[0] if prefetched else None
    return (
        obj.addresses.filter(is_current=True)
        .select_related(
            "administrative_area",
            "administrative_area__parent",
            "administrative_area__parent__parent",
        )
        .first()
    )


def _get_current_location(obj: Establishment) -> GeographicLocation | None:
    prefetched = getattr(obj, "prefetched_current_locations", None)
    if prefetched is not None:
        return prefetched[0] if prefetched else None
    return obj.locations.filter(is_current=True).first()


def _extract_territorial_fields(addr: Address | None) -> dict[str, str]:
    if addr is None:
        return {
            "address": "",
            "ubigeo": "",
            "department": "",
            "province": "",
            "district": "",
        }
    area = addr.administrative_area
    ubigeo = ""
    district = addr.district_raw or ""
    province = addr.province_raw or ""
    department = addr.department_raw or ""

    if area is not None:
        ubigeo = area.ubigeo_code
        district = area.name or district
        if area.parent is not None:
            province = area.parent.name or province
            if area.parent.parent is not None:
                department = area.parent.parent.name or department
    elif addr.ubigeo_raw:
        raw_u = addr.ubigeo_raw.strip()
        ubigeo = raw_u.zfill(6) if raw_u.isdigit() and len(raw_u) <= 6 else raw_u

    return {
        "address": addr.address_normalized or addr.address_raw or "",
        "ubigeo": ubigeo,
        "department": department,
        "province": province,
        "district": district,
    }


def _serialize_public_location(loc: GeographicLocation | None) -> dict[str, Any]:
    if loc is None:
        return {
            "is_mappable": False,
            "confidence_state": GeographicLocation.ConfidenceState.SIN_COORDENADAS,
            "precision_level": GeographicLocation.PrecisionLevel.NINGUNA,
            "corroboration_result": GeographicLocation.CorroborationResult.NOT_EVALUATED,
            "lat": None,
            "lon": None,
            "warning_message": NON_MAPPABLE_WARNING_MESSAGE,
        }

    coords = loc.effective_coordinates
    is_truly_mappable = bool(loc.is_mappable and coords is not None)
    if is_truly_mappable and coords is not None:
        lat_val: float | None = float(coords[0])
        lon_val: float | None = float(coords[1])
        warning: str | None = None
    else:
        lat_val = None
        lon_val = None
        if loc.corroboration_result == GeographicLocation.CorroborationResult.NO_COVERAGE:
            warning = NO_COVERAGE_WARNING_MESSAGE
        else:
            warning = NON_MAPPABLE_WARNING_MESSAGE

    return {
        "is_mappable": is_truly_mappable,
        "confidence_state": loc.confidence_state,
        "precision_level": loc.precision_level,
        "corroboration_result": loc.corroboration_result,
        "lat": lat_val,
        "lon": lon_val,
        "warning_message": warning,
    }


def _serialize_provenance(obj: Establishment, *, detailed: bool) -> dict[str, Any]:
    source = obj.source
    evidence = obj.primary_evidence
    run = evidence.ingestion_run if evidence is not None else None
    resource = run.source_resource if run is not None else None

    snapshot_date: str | None = None
    if run is not None and run.finished_at is not None:
        snapshot_date = run.finished_at.date().isoformat()
    elif obj.captured_at is not None:
        snapshot_date = obj.captured_at.date().isoformat()

    license_label = source.get_license_type_display() if source is not None else ""
    base = {
        "source_code": source.code if source is not None else "",
        "source_name": source.name if source is not None else "",
        "institution": source.institution if source is not None else "",
        "license": license_label,
        "source_snapshot_date": snapshot_date,
        "captured_at": obj.captured_at.isoformat() if obj.captured_at else None,
        "last_verified_at": obj.last_verified_at.isoformat() if obj.last_verified_at else None,
    }
    if detailed:
        official_url = ""
        if evidence is not None and evidence.source_url:
            official_url = evidence.source_url
        elif resource is not None and resource.canonical_url:
            official_url = resource.canonical_url
        elif source is not None and source.terms_url:
            official_url = source.terms_url

        attribution = (
            f"Fuente oficial: {source.name} ({source.institution}), bajo licencia {license_label}."
            if source is not None
            else DEFAULT_RENIPRESS_ATTRIBUTION
        )
        base.update(
            {
                "official_source_url": official_url or None,
                "attribution_text": attribution,
                "known_limitations": list(DEFAULT_KNOWN_LIMITATIONS),
            }
        )
    return base


class EstablishmentListItemSerializer(serializers.Serializer):
    """Lista blanca explicita para GET /api/v1/establishments."""

    id = serializers.SerializerMethodField()
    cod_ipress = serializers.CharField(read_only=True)
    name = serializers.CharField(read_only=True)
    category = serializers.SerializerMethodField()
    institution = serializers.SerializerMethodField()
    sector = serializers.SerializerMethodField()
    status = serializers.CharField(source="operational_status", read_only=True)
    address = serializers.SerializerMethodField()
    ubigeo = serializers.SerializerMethodField()
    department = serializers.SerializerMethodField()
    province = serializers.SerializerMethodField()
    district = serializers.SerializerMethodField()
    location = serializers.SerializerMethodField()
    provenance = serializers.SerializerMethodField()

    def _territorial(self, obj: Establishment) -> dict[str, str]:
        cache_attr = "_cached_api_territorial"
        cached = getattr(obj, cache_attr, None)
        if cached is None:
            cached = _extract_territorial_fields(_get_current_address(obj))
            setattr(obj, cache_attr, cached)
        return cached

    def get_id(self, obj: Establishment) -> str:
        return f"est_{obj.cod_ipress}"

    def get_category(self, obj: Establishment) -> str:
        return obj.establishment_type.category_code if obj.establishment_type_id else ""

    def get_institution(self, obj: Establishment) -> str:
        if not obj.organization_id:
            return ""
        return obj.organization.short_name or obj.organization.name

    def get_sector(self, obj: Establishment) -> str:
        return obj.organization.sector_type if obj.organization_id else ""

    def get_address(self, obj: Establishment) -> str:
        return self._territorial(obj)["address"]

    def get_ubigeo(self, obj: Establishment) -> str:
        return self._territorial(obj)["ubigeo"]

    def get_department(self, obj: Establishment) -> str:
        return self._territorial(obj)["department"]

    def get_province(self, obj: Establishment) -> str:
        return self._territorial(obj)["province"]

    def get_district(self, obj: Establishment) -> str:
        return self._territorial(obj)["district"]

    def get_location(self, obj: Establishment) -> dict[str, Any]:
        return _serialize_public_location(_get_current_location(obj))

    def get_provenance(self, obj: Establishment) -> dict[str, Any]:
        return _serialize_provenance(obj, detailed=False)


class EstablishmentDetailSerializer(EstablishmentListItemSerializer):
    """Lista blanca explicita para GET /api/v1/establishments/{cod_ipress}."""

    classification = serializers.SerializerMethodField()
    facility_type = serializers.SerializerMethodField()
    organization_name = serializers.SerializerMethodField()
    disa = serializers.CharField(source="disa_name", read_only=True)
    red = serializers.CharField(source="red_name", read_only=True)
    microred = serializers.CharField(source="microred_name", read_only=True)
    phone = serializers.SerializerMethodField()
    phone_warning = serializers.SerializerMethodField()
    schedule_text = serializers.SerializerMethodField()
    schedule_warning = serializers.SerializerMethodField()
    disclaimer = serializers.SerializerMethodField()

    def get_classification(self, obj: Establishment) -> str:
        return obj.establishment_type.classification if obj.establishment_type_id else ""

    def get_facility_type(self, obj: Establishment) -> str:
        return obj.establishment_type.facility_type if obj.establishment_type_id else ""

    def get_organization_name(self, obj: Establishment) -> str:
        return obj.organization.name if obj.organization_id else ""

    def get_phone(self, obj: Establishment) -> str | None:
        if obj.phone_is_placeholder:
            return None
        val = (obj.phone_normalized or "").strip()
        return val or None

    def get_phone_warning(self, obj: Establishment) -> str | None:
        if self.get_phone(obj) is None:
            return None
        return UNVERIFIED_CONTACT_WARNING

    def get_schedule_text(self, obj: Establishment) -> str | None:
        val = (obj.schedule_raw or "").strip()
        return val or None

    def get_schedule_warning(self, obj: Establishment) -> str | None:
        if self.get_schedule_text(obj) is None:
            return None
        return UNVERIFIED_CONTACT_WARNING

    def get_provenance(self, obj: Establishment) -> dict[str, Any]:
        return _serialize_provenance(obj, detailed=True)

    def get_disclaimer(self, obj: Establishment) -> str:
        return NON_CLINICAL_DISCLAIMER


def serialize_geojson_feature(obj: Establishment) -> dict[str, Any] | None:
    """Serializa un establecimiento mapeable como Feature GeoJSON ligera (EPSG:4326).

    Retorna None si la ubicacion no es estrictamente mapeable o carece de coordenadas
    efectivas dentro de Peru (defensa en profundidad).
    """
    loc = _get_current_location(obj)
    if loc is None or not loc.is_mappable:
        return None
    coords = loc.effective_coordinates
    if coords is None:
        return None
    lat, lon = float(coords[0]), float(coords[1])
    terr = _extract_territorial_fields(_get_current_address(obj))
    return {
        "type": "Feature",
        "id": f"est_{obj.cod_ipress}",
        "geometry": {
            "type": "Point",
            "coordinates": [lon, lat],
        },
        "properties": {
            "cod_ipress": obj.cod_ipress,
            "name": obj.name,
            "category": obj.establishment_type.category_code if obj.establishment_type_id else "",
            "sector": obj.organization.sector_type if obj.organization_id else "",
            "confidence_state": loc.confidence_state,
            "precision_level": loc.precision_level,
            "ubigeo": terr["ubigeo"],
        },
    }
