"""Pruebas funcionales, de seguridad, lista blanca, throttling y N+1 para F4-04.

Valida los tres endpoints de solo lectura:
- GET /api/v1/establishments
- GET /api/v1/establishments/{cod_ipress}
- GET /api/v1/establishments/locations

Conserva SANVIA_PUBLIC_CATALOG_ENABLED=False por defecto y solo usa override_settings
en pruebas aisladas. No simula pruebas espaciales PostGIS (ver test_postgis_integration.py).
"""

from __future__ import annotations

import hashlib
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.establishments.api_exceptions import EstablishmentsPublicAnonThrottle
from apps.establishments.models import (
    Address,
    AdministrativeArea,
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource
from apps.validation.models import Review, ValidationIssue

User = get_user_model()


def _flatten_keys_and_strings(obj, keys_out: set[str], strings_out: list[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys_out.add(str(k))
            _flatten_keys_and_strings(v, keys_out, strings_out)
    elif isinstance(obj, list):
        for item in obj:
            _flatten_keys_and_strings(item, keys_out, strings_out)
    elif isinstance(obj, str):
        strings_out.append(obj)


@pytest.fixture(autouse=True)
def _clear_throttle_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def directory_fixture(db):
    """Crea un conjunto controlado de establecimientos cubriendo todos los estados editoriales y geograficos."""
    now = timezone.now()
    reviewer = User.objects.create_user(
        username="reviewer_secret_user",
        password="ComplexPassword123!",
        is_staff=True,
    )
    src = Source.objects.create(
        code="SRC-01",
        name="RENIPRESS (SUSALUD - PNDA)",
        institution="SUSALUD / MINSA",
        license_type=Source.LicenseType.ODC_BY,
        redistribution_allowed=True,
        terms_url="https://opendatacommons.org/licenses/by/1-0/",
    )
    res = SourceResource.objects.create(
        source=src,
        resource_identifier="renipress-csv",
        canonical_url="https://www.datosabiertos.gob.pe/dataset/renipress",
        format=SourceResource.Format.CSV,
    )
    run = IngestionRun.objects.create(
        source_resource=res,
        extraction_method="STREAMING_CSV",
        run_status=IngestionRun.RunStatus.COMPLETED,
        finished_at=now,
    )

    org_minsa = Organization.objects.create(
        name="MINISTERIO DE SALUD",
        short_name="MINSA",
        sector_type=Organization.SectorType.PUBLICO,
    )
    org_priv = Organization.objects.create(
        name="CLINICA PRIVADA DEL SUR",
        short_name="PRIVSUR",
        sector_type=Organization.SectorType.PRIVADO,
    )

    et_iii1 = EstablishmentType.objects.create(
        classification="HOSPITAL DE ATENCION GENERAL",
        facility_type="ESTABLECIMIENTO DE SALUD CON INTERNAMIENTO",
        category_code="III-1",
    )
    et_i3 = EstablishmentType.objects.create(
        classification="CENTRO DE SALUD",
        facility_type="ESTABLECIMIENTO DE SALUD SIN INTERNAMIENTO",
        category_code="I-3",
    )
    et_sincat = EstablishmentType.objects.create(
        classification="CONSULTORIO MEDICO",
        facility_type="ESTABLECIMIENTO SIN INTERNAMIENTO",
        category_code="SIN CATEGORIA",
    )

    # Jerarquia territorial (incluyendo cero inicial 01)
    dep_01 = AdministrativeArea.objects.create(
        ubigeo_code="01", level=AdministrativeArea.Level.DEP, name="AMAZONAS"
    )
    prov_0101 = AdministrativeArea.objects.create(
        ubigeo_code="0101", level=AdministrativeArea.Level.PROV, name="CHACHAPOYAS", parent=dep_01
    )
    dist_010101 = AdministrativeArea.objects.create(
        ubigeo_code="010101", level=AdministrativeArea.Level.DIST, name="CHACHAPOYAS", parent=prov_0101
    )

    dep_15 = AdministrativeArea.objects.create(
        ubigeo_code="15", level=AdministrativeArea.Level.DEP, name="LIMA"
    )
    prov_1501 = AdministrativeArea.objects.create(
        ubigeo_code="1501", level=AdministrativeArea.Level.PROV, name="LIMA", parent=dep_15
    )
    dist_150101 = AdministrativeArea.objects.create(
        ubigeo_code="150101", level=AdministrativeArea.Level.DIST, name="LIMA", parent=prov_1501
    )

    def make_est(
        *,
        cod: str,
        name: str,
        et: EstablishmentType,
        org: Organization,
        op_status: str = Establishment.OperationalStatus.ACTIVO,
        ed_status: str = Establishment.EditorialStatus.PUBLICADO,
        visible: bool = True,
        area: AdministrativeArea | None = dist_150101,
        ubigeo_raw: str = "150101",
        addr_text: str = "AV. ALFONSO UGARTE 825",
        phone_raw: str = "01-4313799",
        phone_norm: str = "01-4313799",
        phone_placeholder: bool = False,
        schedule_raw: str = "24 HORAS",
        lat: str | None = "-12.0464000",
        lon: str | None = "-77.0428000",
        conf: str = GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO,
        mappable: bool = True,
        corrob_res: str = GeographicLocation.CorroborationResult.MATCH,
        validated: bool = False,
    ) -> Establishment:
        ev = Evidence.objects.create(
            ingestion_run=run,
            external_record_id=cod,
            source_url=res.canonical_url,
            payload_sha256=hashlib.sha256(cod.encode()).hexdigest(),
            raw_payload_json={"SECRET_RAW_FIELD": f"RAW_PAYLOAD_{cod}"},
        )
        est = Establishment.objects.create(
            source=src,
            origin_identifier=cod,
            cod_ipress=cod,
            name=name,
            establishment_type=et,
            organization=org,
            operational_status=op_status,
            editorial_status=ed_status,
            is_publicly_visible=visible,
            phone_raw=phone_raw,
            phone_normalized=phone_norm,
            phone_is_placeholder=phone_placeholder,
            schedule_raw=schedule_raw,
            disa_name="DIRIS LIMA CENTRO",
            red_name="RED LIMA",
            microred_name="MICRORED CENTRO",
            last_verified_at=now if visible else None,
            primary_evidence=ev,
        )
        Address.objects.create(
            establishment=est,
            administrative_area=area,
            address_raw=addr_text,
            address_normalized=addr_text,
            ubigeo_raw=ubigeo_raw,
            department_raw="LORETO" if ubigeo_raw == "160109" else "",
            province_raw="MAYNAS" if ubigeo_raw == "160109" else "",
            district_raw="PUTUMAYO" if ubigeo_raw == "160109" else "",
            is_current=True,
            evidence=ev,
        )
        loc_kwargs = dict(
            establishment=est,
            raw_norte_lat=Decimal(lat) if lat is not None else None,
            raw_este_lon=Decimal(lon) if lon is not None else None,
            confidence_state=conf,
            precision_level=(
                GeographicLocation.PrecisionLevel.EXACTA
                if lat is not None
                else GeographicLocation.PrecisionLevel.NINGUNA
            ),
            corroboration_result=corrob_res,
            is_mappable=mappable,
            is_current=True,
            evidence=ev,
        )
        if validated and lat is not None and lon is not None:
            loc_kwargs["validated_lat"] = Decimal(lat)
            loc_kwargs["validated_lon"] = Decimal(lon)
            loc_kwargs["last_verified_at"] = now
        GeographicLocation.objects.create(**loc_kwargs)

        # Agregar Review y ValidationIssue internos para probar que NUNCA se filtran
        issue = ValidationIssue.objects.create(
            ingestion_run=run,
            entity_type="Establishment",
            entity_id=str(est.pk),
            issue_code="INTERNAL_QA_MARKER",
            severity=ValidationIssue.Severity.BAJA,
            description=f"INTERNAL_ISSUE_SECRET_{cod}",
        )
        Review.objects.create(
            reviewer_user=reviewer,
            entity_type="Establishment",
            entity_id=str(est.pk),
            validation_issue=issue,
            action=Review.Action.APROBAR,
            rationale=f"INTERNAL_REVIEW_NOTE_SECRET_{cod}",
        )
        return est

    # 1. Publicable, mapeable en Lima (150101), PUBLICO, III-1
    est_lima_mappable = make_est(
        cod="00002806",
        name="HOSPITAL NACIONAL ARZOBISPO LOAYZA",
        et=et_iii1,
        org=org_minsa,
        area=dist_150101,
        ubigeo_raw="150101",
        lat="-12.0499000",
        lon="-77.0428000",
        conf=GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO,
        mappable=True,
    )
    # 2. Publicable, mapeable en Amazonas (010101, cero inicial), PRIVADO, I-3, con phone placeholder
    est_amaz_mappable = make_est(
        cod="00005100",
        name="CENTRO MEDICO CHACHAPOYAS",
        et=et_i3,
        org=org_priv,
        area=dist_010101,
        ubigeo_raw="010101",
        addr_text="JR. AMAZONAS 410",
        phone_raw="NO TIENE",
        phone_norm="",
        phone_placeholder=True,
        schedule_raw="",
        lat="-6.2294000",
        lon="-77.8728000",
        conf=GeographicLocation.ConfidenceState.VERIFICADA_MANUALMENTE,
        mappable=True,
        validated=True,
    )
    # 3. Publicable, NO mapeable (UBIGEO legado 160109 en NO_COVERAGE, coords crudas NO deben filtrarse)
    est_160109_unmapped = make_est(
        cod="00031444",
        name="CENTRO MEDICO CACHUY",
        et=et_sincat,
        org=org_minsa,
        area=None,
        ubigeo_raw="160109",
        addr_text="CALLE PRINCIPAL S/N",
        lat="-3.7275841",
        lon="-73.2524870",
        conf=GeographicLocation.ConfidenceState.DECLARADA_EN_PERU,
        mappable=False,
        corrob_res=GeographicLocation.CorroborationResult.NO_COVERAGE,
    )
    # 4. Inactivo (BAJA_DEFINITIVA) -> NUNCA expuesto
    est_inactive = make_est(
        cod="00099901",
        name="ESTABLECIMIENTO CERRADO DEFINITIVO",
        et=et_i3,
        org=org_minsa,
        op_status=Establishment.OperationalStatus.BAJA_DEFINITIVA,
        ed_status=Establishment.EditorialStatus.RETIRADO,
        visible=False,
        mappable=False,
        conf=GeographicLocation.ConfidenceState.DECLARADA_EN_PERU,
    )
    # 5. Activo pero NO publicado (APROBACION_LOTE, is_publicly_visible=False) -> NUNCA expuesto
    est_unpublished = make_est(
        cod="00099902",
        name="HOSPITAL EN APROBACION PENDIENTE",
        et=et_iii1,
        org=org_minsa,
        op_status=Establishment.OperationalStatus.ACTIVO,
        ed_status=Establishment.EditorialStatus.APROBACION_LOTE,
        visible=False,
        mappable=True,
        conf=GeographicLocation.ConfidenceState.COINCIDENTE_CON_DISTRITO,
    )

    return {
        "lima": est_lima_mappable,
        "amazonas": est_amaz_mappable,
        "legacy_160109": est_160109_unmapped,
        "inactive": est_inactive,
        "unpublished": est_unpublished,
    }


@pytest.mark.unit
def test_feature_flag_default_is_false_and_blocks_all_endpoints_with_zero_queries(
    directory_fixture, django_assert_num_queries
):
    """SANVIA_PUBLIC_CATALOG_ENABLED=False debe bloquear los 3 endpoints con 503 RFC 7807 y 0 queries."""
    assert settings.SANVIA_PUBLIC_CATALOG_ENABLED is False
    client = APIClient()

    for url in (
        "/api/v1/establishments",
        "/api/v1/establishments/00002806",
        "/api/v1/establishments/locations",
    ):
        with django_assert_num_queries(0):
            resp = client.get(url)
        assert resp.status_code == 503
        assert resp["Content-Type"].startswith("application/problem+json")
        assert resp["Cache-Control"] == "no-store"
        body = resp.json()
        assert body["status"] == 503
        assert body["type"] == "https://sanvia.pe/problems/public-catalog-disabled"
        assert "00002806" not in str(body)
        assert "data" not in body
        assert "features" not in body


@pytest.mark.unit
@override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True)
def test_list_search_filters_pagination_and_deterministic_sort(directory_fixture):
    client = APIClient()

    # 1. Sin filtros: solo los 3 publicables (excluye inactivo y no publicado)
    resp = client.get("/api/v1/establishments")
    assert resp.status_code == 200
    body = resp.json()
    assert body["meta"] == {"total": 3, "page": 1, "page_size": 20, "total_pages": 1}
    codes = [item["cod_ipress"] for item in body["data"]]
    assert codes == ["00031444", "00005100", "00002806"]  # name_asc determinista
    assert "00099901" not in codes
    assert "00099902" not in codes

    # 2. Busqueda textual por nombre y por COD_IPRESS
    resp_q = client.get("/api/v1/establishments?q=Loayza")
    assert resp_q.status_code == 200
    assert [i["cod_ipress"] for i in resp_q.json()["data"]] == ["00002806"]

    resp_cod = client.get("/api/v1/establishments?q=00005100")
    assert resp_cod.status_code == 200
    assert [i["cod_ipress"] for i in resp_cod.json()["data"]] == ["00005100"]

    # 3. Filtros territoriales preservando ceros iniciales y UBIGEO legado 160109
    assert [i["cod_ipress"] for i in client.get("/api/v1/establishments?department_code=01").json()["data"]] == ["00005100"]
    assert [i["cod_ipress"] for i in client.get("/api/v1/establishments?province_code=0101").json()["data"]] == ["00005100"]
    assert [i["cod_ipress"] for i in client.get("/api/v1/establishments?ubigeo=010101").json()["data"]] == ["00005100"]
    assert [i["cod_ipress"] for i in client.get("/api/v1/establishments?ubigeo=160109").json()["data"]] == ["00031444"]

    # 4. Filtros por sector, organizacion, categoria, mappable_only y confidence_state
    assert [i["cod_ipress"] for i in client.get("/api/v1/establishments?sector=PRIVADO").json()["data"]] == ["00005100"]
    assert [i["cod_ipress"] for i in client.get("/api/v1/establishments?organization=MINSA").json()["data"]] == ["00031444", "00002806"]
    assert [i["cod_ipress"] for i in client.get("/api/v1/establishments?category=SIN_CATEGORIA").json()["data"]] == ["00031444"]
    assert [i["cod_ipress"] for i in client.get("/api/v1/establishments?category=III-1").json()["data"]] == ["00002806"]
    assert [i["cod_ipress"] for i in client.get("/api/v1/establishments?mappable_only=true").json()["data"]] == ["00005100", "00002806"]
    assert [
        i["cod_ipress"]
        for i in client.get("/api/v1/establishments?confidence_state=VERIFICADA_MANUALMENTE").json()["data"]
    ] == ["00005100"]

    # 5. Paginacion y orden determinista sin duplicados entre paginas
    p1 = client.get("/api/v1/establishments?sort=name_desc&page=1&page_size=2").json()
    p2 = client.get("/api/v1/establishments?sort=name_desc&page=2&page_size=2").json()
    assert p1["meta"] == {"total": 3, "page": 1, "page_size": 2, "total_pages": 2}
    assert p2["meta"] == {"total": 3, "page": 2, "page_size": 2, "total_pages": 2}
    all_paged_codes = [i["cod_ipress"] for i in p1["data"]] + [i["cod_ipress"] for i in p2["data"]]
    assert all_paged_codes == ["00002806", "00005100", "00031444"]
    assert len(set(all_paged_codes)) == 3

    # 6. Parametros invalidos devuelven 400 RFC 7807
    for bad_qs in (
        f"q={'x' * 121}",
        "department_code=1",
        "province_code=150",
        "ubigeo=1501",
        "sector=OTRO",
        "category=IV-9",
        "mappable_only=talvez",
        "confidence_state=INVENTADO",
        "sort=random",
        "page=0",
        "page_size=101",
    ):
        r = client.get(f"/api/v1/establishments?{bad_qs}")
        assert r.status_code == 400, f"Expected 400 for {bad_qs}, got {r.status_code}"
        assert r["Content-Type"].startswith("application/problem+json")
        assert r.json()["status"] == 400


@pytest.mark.unit
@override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True)
def test_detail_ficha_valid_non_mappable_placeholder_and_error_cases(directory_fixture):
    client = APIClient()

    # 1. Ficha valida mapeable
    r_ok = client.get("/api/v1/establishments/00002806")
    assert r_ok.status_code == 200
    d_ok = r_ok.json()["data"]
    assert d_ok["id"] == "est_00002806"
    assert d_ok["cod_ipress"] == "00002806"
    assert d_ok["location"]["is_mappable"] is True
    assert d_ok["location"]["lat"] == pytest.approx(-12.0499)
    assert d_ok["location"]["lon"] == pytest.approx(-77.0428)
    assert d_ok["location"]["warning_message"] is None
    assert d_ok["phone"] == "01-4313799"
    assert d_ok["phone_warning"] is not None
    assert d_ok["schedule_text"] == "24 HORAS"
    assert d_ok["schedule_warning"] is not None
    assert d_ok["provenance"]["source_code"] == "SRC-01"
    assert d_ok["provenance"]["license"] == "ODC-By 1.0"
    assert d_ok["provenance"]["official_source_url"] == "https://www.datosabiertos.gob.pe/dataset/renipress"
    assert d_ok["provenance"]["captured_at"] is not None
    assert d_ok["provenance"]["last_verified_at"] is not None
    assert "Linea 113" in d_ok["disclaimer"]

    # 2. Ficha valida con telefono placeholder -> phone=None (no expone "NO TIENE")
    r_ph = client.get("/api/v1/establishments/00005100")
    assert r_ph.status_code == 200
    d_ph = r_ph.json()["data"]
    assert d_ph["phone"] is None
    assert d_ph["phone_warning"] is None
    assert "NO TIENE" not in str(d_ph)

    # 3. Ficha valida NO mapeable (160109 NO_COVERAGE) -> lat/lon null + advertencia clara
    r_nm = client.get("/api/v1/establishments/00031444")
    assert r_nm.status_code == 200
    d_nm = r_nm.json()["data"]
    assert d_nm["ubigeo"] == "160109"
    assert d_nm["location"]["is_mappable"] is False
    assert d_nm["location"]["lat"] is None
    assert d_nm["location"]["lon"] is None
    assert d_nm["location"]["corroboration_result"] == "NO_COVERAGE"
    assert d_nm["location"]["warning_message"] is not None
    assert "-3.7275841" not in str(d_nm)
    assert "-73.252487" not in str(d_nm)

    # 4. Codigo malformado -> 400 RFC 7807
    for bad_cod in ("123", "ABCDEFGH", "000028061"):
        r_bad = client.get(f"/api/v1/establishments/{bad_cod}")
        assert r_bad.status_code == 400
        assert r_bad["Content-Type"].startswith("application/problem+json")

    # 5. Inexistente, inactivo y no publicable -> 404 RFC 7807
    for missing_cod in ("99999999", "00099901", "00099902"):
        r_404 = client.get(f"/api/v1/establishments/{missing_cod}")
        assert r_404.status_code == 404
        assert r_404["Content-Type"].startswith("application/problem+json")


@pytest.mark.unit
@override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True)
def test_locations_geojson_bbox_limit_and_unmapped_metadata(directory_fixture):
    client = APIClient()

    # 1. Sin bbox: devuelve solo los 2 mapeables y reporta 1 coincidente excluido del mapa (160109)
    r = client.get("/api/v1/establishments/locations")
    assert r.status_code == 200
    body = r.json()
    assert body["type"] == "FeatureCollection"
    assert body["meta"]["mapped_count"] == 2
    assert body["meta"]["total_mapped_matching"] == 2
    assert body["meta"]["unmapped_matching_count"] == 1
    assert body["meta"]["truncated"] is False
    assert body["meta"]["crs"] == "EPSG:4326"
    feat_codes = [f["properties"]["cod_ipress"] for f in body["features"]]
    assert feat_codes == ["00002806", "00005100"]
    assert "00031444" not in feat_codes  # NO mapeable excluido estrictamente

    # Verificar orden GeoJSON [lon, lat]
    f_lima = body["features"][0]
    assert f_lima["geometry"]["type"] == "Point"
    assert f_lima["geometry"]["coordinates"] == pytest.approx([-77.0428, -12.0499])

    # 2. Filtro bbox sobre Lima
    r_bbox = client.get("/api/v1/establishments/locations?bbox=-77.2,-12.2,-76.9,-11.9")
    assert r_bbox.status_code == 200
    assert [f["properties"]["cod_ipress"] for f in r_bbox.json()["features"]] == ["00002806"]

    # 3. Limite de resultados
    r_lim = client.get("/api/v1/establishments/locations?limit=1")
    assert r_lim.status_code == 200
    assert r_lim.json()["meta"]["mapped_count"] == 1
    assert r_lim.json()["meta"]["truncated"] is True

    # 4. Bounding box invalido y limit fuera de rango -> 400 RFC 7807
    for bad_qs in (
        "bbox=invalid",
        "bbox=-77.0,-12.0,-77.5,-11.0",  # invertido
        "bbox=-90.0,-12.0,-77.0,-11.0",  # fuera de Peru
        "bbox=-77.0,-12.0,-76.0,5.0",    # fuera de Peru
        "limit=0",
        "limit=2001",
    ):
        r_bad = client.get(f"/api/v1/establishments/locations?{bad_qs}")
        assert r_bad.status_code == 400, f"Expected 400 for {bad_qs}"
        assert r_bad["Content-Type"].startswith("application/problem+json")


@pytest.mark.unit
@override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True)
def test_security_whitelist_no_internal_leakage_readonly_and_sanitized_500(directory_fixture):
    client = APIClient()

    # 1. Inspeccion exhaustiva de claves y valores en los 3 endpoints
    forbidden_keys = {
        "reviewer_user_id",
        "reviewer_user",
        "rationale",
        "raw_payload_json",
        "factual_metadata_json",
        "phone_raw",
        "raw_norte_lat",
        "raw_este_lon",
        "primary_evidence_id",
        "ingestion_run_id",
        "validation_issues",
    }
    forbidden_substrings = (
        "RAW_PAYLOAD_",
        "INTERNAL_REVIEW_NOTE_SECRET_",
        "INTERNAL_ISSUE_SECRET_",
        "reviewer_secret_user",
        "NO TIENE",
        "-3.7275841",
        "-73.252487",
    )

    for url in (
        "/api/v1/establishments",
        "/api/v1/establishments/00002806",
        "/api/v1/establishments/00005100",
        "/api/v1/establishments/00031444",
        "/api/v1/establishments/locations",
    ):
        resp = client.get(url)
        assert resp.status_code == 200
        keys: set[str] = set()
        strings: list[str] = []
        _flatten_keys_and_strings(resp.json(), keys, strings)
        assert forbidden_keys.isdisjoint(keys), f"Claves prohibidas en {url}: {keys & forbidden_keys}"
        joined = " ".join(strings)
        for secret in forbidden_substrings:
            assert secret not in joined, f"Fuga '{secret}' detectada en {url}"

    # 2. Metodos de escritura bloqueados (405 RFC 7807) sin mutar datos
    before_count = Establishment.objects.count()
    for method in ("post", "put", "patch", "delete"):
        r_mut = getattr(client, method)("/api/v1/establishments", data={"name": "HACK"})
        assert r_mut.status_code == 405
        assert r_mut["Content-Type"].startswith("application/problem+json")
    assert Establishment.objects.count() == before_count

    # 3. Error interno 500 saneado (sin trazas ni detalles internos)
    with patch(
        "apps.establishments.api_views.filter_and_sort_establishments",
        side_effect=RuntimeError("SECRET_DB_INTERNAL_CONNECTION_STRING"),
    ):
        r_500 = client.get("/api/v1/establishments")
    assert r_500.status_code == 500
    assert r_500["Content-Type"].startswith("application/problem+json")
    assert "SECRET_DB_INTERNAL_CONNECTION_STRING" not in str(r_500.json())
    assert "Traceback" not in str(r_500.json())


@pytest.mark.unit
@override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True)
def test_throttling_returns_429_with_retry_after(directory_fixture):
    """Verifica respuesta 429 RFC 7807 y cabecera Retry-After al exceder limite por IP."""
    client = APIClient()
    with patch.object(EstablishmentsPublicAnonThrottle, "get_rate", return_value="2/min"):
        assert client.get("/api/v1/establishments").status_code == 200
        assert client.get("/api/v1/establishments").status_code == 200
        r_429 = client.get("/api/v1/establishments")

    assert r_429.status_code == 429
    assert r_429["Content-Type"].startswith("application/problem+json")
    assert "Retry-After" in r_429
    assert int(r_429["Retry-After"]) >= 1
    assert r_429.json()["status"] == 429


@pytest.mark.unit
@override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True)
def test_list_endpoint_avoids_n_plus_1_queries(directory_fixture, django_assert_num_queries):
    """El numero de consultas SQL es constante (COUNT + SELECT + 2 Prefetch = 4), sin N+1."""
    client = APIClient()
    with django_assert_num_queries(4):
        resp_1 = client.get("/api/v1/establishments?page_size=1")
    assert resp_1.status_code == 200

    with django_assert_num_queries(4):
        resp_all = client.get("/api/v1/establishments?page_size=20")
    assert resp_all.status_code == 200
    assert len(resp_all.json()["data"]) == 3
