"""Pruebas unitarias de logica no espacial, esquemas Pydantic y arranque DRF."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError
from rest_framework.test import APIClient

from apps.ingestion.connectors.base import compute_sha256
from apps.validation.schemas import SyntheticDocumentRow, SyntheticEstablishmentRow


@pytest.mark.unit
def test_django_and_drf_health_endpoint_boot():
    client = APIClient()
    response = client.get("/api/v1/health/")
    assert response.status_code == 200
    payload = response.json()
    assert payload["service"] == "sanvia-backend"
    assert payload["phase"] == "F3"
    assert payload["status"] == "ok"
    assert payload["public_catalog_enabled"] is False


@pytest.mark.unit
def test_compute_sha256_is_deterministic():
    first = compute_sha256(b"sanvia-synthetic-payload")
    second = compute_sha256(b"sanvia-synthetic-payload")
    different = compute_sha256(b"sanvia-synthetic-payload-v2")
    assert len(first) == 64
    assert first == second
    assert first != different


@pytest.mark.unit
def test_pydantic_establishment_row_spatial_and_placeholder_rules():
    valid = SyntheticEstablishmentRow(
        external_record_id="SYN-1",
        cod_ipress="90000001",
        name="CENTRO SINTETICO",
        ubigeo="150101",
        operational_status="ACTIVO",
        norte_lat=Decimal("-12.0464"),
        este_lon=Decimal("-77.0428"),
        phone_raw="NO TIENE",
    )
    assert valid.evaluate_spatial_warnings() == []
    assert valid.phone_is_placeholder is True

    zero_coord = SyntheticEstablishmentRow(
        external_record_id="SYN-2",
        cod_ipress="90000002",
        name="PUESTO SINTETICO",
        ubigeo="150102",
        operational_status="ACTIVO",
        norte_lat=Decimal("0"),
        este_lon=Decimal("0"),
    )
    codes = [c for c, _, _ in zero_coord.evaluate_spatial_warnings()]
    assert codes == ["COORDENADA_INVALIDA"]

    out_of_peru = SyntheticEstablishmentRow(
        external_record_id="SYN-3",
        cod_ipress="90000003",
        name="HOSPITAL SINTETICO",
        ubigeo="150103",
        operational_status="ACTIVO",
        norte_lat=Decimal("40.4168"),
        este_lon=Decimal("-3.7038"),
    )
    codes_out = [c for c, _, _ in out_of_peru.evaluate_spatial_warnings()]
    assert codes_out == ["FUERA_DE_PERU"]


@pytest.mark.unit
def test_pydantic_document_row_rejects_unsafe_url_scheme():
    with pytest.raises(ValidationError):
        SyntheticDocumentRow(
            external_record_id="SYN-DOC-BAD",
            norm_number="RM-001",
            title="Documento sintetico con URL maliciosa",
            document_type="RM",
            official_url="javascript:alert(1)",
        )
