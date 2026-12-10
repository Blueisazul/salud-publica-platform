"""Pruebas del motor determinista de calidad geografica F4-02 (positivos, negativos y limites)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from apps.ingestion.connectors.renipress import RenipressPndaConnector
from apps.validation.geo_quality import (
    compute_cluster_id,
    count_raw_decimal_places,
    distance_to_declared_department_km,
    evaluate_address_completeness,
    is_low_precision_coordinate,
    is_suspected_lat_lon_swap,
    rounded_coordinate_key,
)
from apps.validation.schemas import RenipressEstablishmentRow

CSV_HEADER = (
    "INSTITUCION;COD_IPRESS;NOMBRE;CLASIFICACION;TIPO_ESTABLECIMIENTO;"
    "DEPARTAMENTO;PROVINCIA;DISTRITO;UBIGEO;DIRECCION;CO_DISA;COD_RED;COD_MICRORRED;"
    "DISA;RED;MICRORED;COD_UE;UNIDAD_EJECUTORA;CATEGORIA;TELEFONO;HORARIO;"
    "INICIO_ACTIVIDAD;ESTADO;NORTE;ESTE;IMAGEN_1;FE_ACT_IMAGEN_1;IMAGEN_2;FE_ACT_IMAGEN_2;IMAGEN_3;FE_ACT_IMAGEN_3"
)


def _csv_row(
    cod: str,
    *,
    name: str = "CENTRO DE SALUD PRUEBA",
    dept: str = "LIMA",
    prov: str = "LIMA",
    dist: str = "LIMA",
    ubigeo: str = "150101",
    direccion: str = "AV. UNIVERSITARIA 1234",
    estado: str = "ACTIVO",
    norte: str = "-12.0463740",
    este: str = "-77.0427930",
) -> str:
    return (
        f"MINSA;{cod};{name};CENTROS DE SALUD;SIN INTERNAMIENTO;"
        f"{dept};{prov};{dist};{ubigeo};{direccion};;;;;;;;;I-3;01-5550001;08-20;"
        f"2020-01-01 00:00:00;{estado};{norte};{este};;;;;;"
    )


@pytest.mark.unit
def test_precision_swap_distance_and_address_rules_positive_negative_and_boundaries():
    # 1. Precision: <=2 decimales insuficiente; >=3 aceptable sin falsos positivos
    assert count_raw_decimal_places("-12.05") == 2
    assert is_low_precision_coordinate("-12.05", "-77.04279") is True
    assert is_low_precision_coordinate("-12.046", "-77.043") is False
    assert is_low_precision_coordinate("-12.050000", "-77.040000") is False

    # 2. Posible inversion lat/lon (solo si cae fuera de Peru y al invertir cae dentro)
    assert is_suspected_lat_lon_swap(Decimal("-77.0428"), Decimal("-12.0464")) is True
    assert is_suspected_lat_lon_swap(Decimal("-12.0464"), Decimal("-77.0428")) is False
    assert is_suspected_lat_lon_swap(Decimal("40.4168"), Decimal("-3.7038")) is False

    # 3. Distancia al departamento declarado (>500 km como anomalia, 0.00 dentro del departamento)
    assert distance_to_declared_department_km(Decimal("-12.0464"), Decimal("-77.0428"), "150101") == Decimal("0.00")
    assert distance_to_declared_department_km(Decimal("-3.7561"), Decimal("-73.2489"), "160101") == Decimal("0.00")
    lima_in_tacna = distance_to_declared_department_km(Decimal("-18.0266"), Decimal("-70.2480"), "150117")
    assert lima_in_tacna is not None and lima_in_tacna > Decimal("500.00")

    # 4. Direcciones incompletas / placeholder vs validas
    assert evaluate_address_completeness("S/N")[0] == "INCOMPLETE_ADDRESS"
    assert evaluate_address_completeness("AV. 1")[0] == "INCOMPLETE_ADDRESS"
    assert evaluate_address_completeness("AV. ALFONSO UGARTE 848") is None

    # 5. Clave redondeada y cluster_id determinista sin mutar originales
    k1 = rounded_coordinate_key(Decimal("-12.0463741"), Decimal("-77.0427932"))
    k2 = rounded_coordinate_key(Decimal("-12.0463744"), Decimal("-77.0427931"))
    assert k1 == k2 == ("-12.046374", "-77.042793")
    assert compute_cluster_id(*k1) == compute_cluster_id(*k2)
    assert compute_cluster_id(*k1).startswith("CL6-")


@pytest.mark.connectors
def test_renipress_quality_engine_detects_all_geospatial_anomalies_and_preserves_raw(tmp_path):
    csv_path = tmp_path / "renipress_quality_cases.csv"
    csv_path.write_text(
        "\n".join(
            [
                CSV_HEADER,
                # 1. Valido en Peru: DECLARADA_EN_PERU pero is_mappable=False (Decision 2.2)
                _csv_row("00001001", norte="-12.0463740", este="-77.0427930"),
                # 2. Baja precision (<=2 decimales) -> LOW_COORDINATE_PRECISION, raw conservado
                _csv_row("00001002", norte="-12.05", este="-77.04"),
                # 3. Posible inversion lat/lon -> FUERA_DE_PERU + SUSPECTED_LAT_LON_SWAP sin corregir
                _csv_row("00001003", norte="-77.0427930", este="-12.0463740"),
                # 4. Anomalia >500 km (Lima declarado con coordenada en Tacna)
                _csv_row("00001004", ubigeo="150117", dist="LOS OLIVOS", norte="-18.0266225", este="-70.2479835"),
                # 5. Direccion incompleta (S/N) + inactivo
                _csv_row("00001005", direccion="S/N", estado="BAJA DEFINITIVA", norte="-12.060000", este="-77.050000"),
                # 6-7. Cluster redondeado a 6 dec (difiere en 7mo decimal) en distinto UBIGEO -> cluster_id + INCONSISTENCIA_TERRITORIAL
                _csv_row("00001006", ubigeo="150101", norte="-12.1000001", este="-77.1000001"),
                _csv_row("00001007", ubigeo="150102", norte="-12.1000004", este="-77.1000003"),
                # 8-9. Par mismo UBIGEO con direcciones distintas -> DUPLICATE_COORDINATE_DIFFERENT_ADDRESS
                _csv_row("00001008", ubigeo="150103", direccion="JR. LARCO 100", norte="-12.120000", este="-77.030000"),
                _csv_row("00001009", ubigeo="150103", direccion="AV. PARDO 900", norte="-12.120000", este="-77.030000"),
                # 10-11. Par mismo UBIGEO con MISMA direccion -> sin falso positivo DUPLICATE_COORDINATE_DIFFERENT_ADDRESS
                _csv_row("00001010", ubigeo="150104", direccion="AV. SALAVERRY 200", norte="-12.130000", este="-77.035000"),
                _csv_row("00001011", ubigeo="150104", direccion="AV. SALAVERRY 200", norte="-12.130000", este="-77.035000"),
            ]
        ),
        encoding="utf-8",
    )

    connector = RenipressPndaConnector(offline_csv_path=csv_path)
    meta = connector.fetch_metadata()
    artifact = connector.download_or_collect(meta)
    rows, parse_issues, fatal = connector.parse_to_staging(artifact)
    validation = connector.validate(artifact, rows, parse_issues, fatal)

    assert fatal is None
    assert validation.errors_count == 0
    by_id = {r.external_record_id: r for r in validation.valid_records}
    issue_codes = {i.issue_code for i in validation.issues}

    assert {
        "LOW_COORDINATE_PRECISION",
        "FUERA_DE_PERU",
        "SUSPECTED_LAT_LON_SWAP",
        "ANOMALOUS_DEPT_DISTANCE_GT_500KM",
        "INCOMPLETE_ADDRESS",
        "COORDINATE_CLUSTER_MULTI_UBIGEO",
        "DUPLICATE_COORDINATE_DIFFERENT_ADDRESS",
    }.issubset(issue_codes)

    # DECLARADA_EN_PERU nunca es mapeable
    c1 = by_id["00001001"].normalized_data["coordinates"]
    assert c1["confidence_state"] == "DECLARADA_EN_PERU"
    assert c1["is_mappable"] is False

    # Baja precision conserva raw original sin redondear ni corregir
    c2 = by_id["00001002"].normalized_data["coordinates"]
    assert c2["confidence_state"] == "COORDENADA_INVALIDA"
    assert c2["raw_norte_lat"] == "-12.05"
    assert c2["raw_este_lon"] == "-77.04"
    assert c2["is_mappable"] is False

    # Posible inversion NO corrige ni intercambia ejes
    c3 = by_id["00001003"].normalized_data["coordinates"]
    assert c3["confidence_state"] == "FUERA_DE_PERU"
    assert c3["raw_norte_lat"] == "-77.0427930"
    assert c3["raw_este_lon"] == "-12.0463740"

    # Anomalia >500 km registra distancia pero no sobre-afirma error concluyente
    c4 = by_id["00001004"].normalized_data["coordinates"]
    assert Decimal(c4["distance_to_declared_dept_km"]) > Decimal("500.00")
    assert c4["is_mappable"] is False

    # Cluster redondeado a 6 dec asigna cluster_id determinista y conserva raw original (7mo dec)
    c6 = by_id["00001006"].normalized_data["coordinates"]
    c7 = by_id["00001007"].normalized_data["coordinates"]
    assert c6["confidence_state"] == "INCONSISTENCIA_TERRITORIAL"
    assert c6["cluster_id"] == c7["cluster_id"]
    assert c6["cluster_id"].startswith("CL6-")
    assert c6["raw_norte_lat"] == "-12.1000001"
    assert c7["raw_norte_lat"] == "-12.1000004"

    # Par misma direccion no genera DUPLICATE_COORDINATE_DIFFERENT_ADDRESS
    diff_addr_issues = [i for i in validation.issues if i.issue_code == "DUPLICATE_COORDINATE_DIFFERENT_ADDRESS"]
    assert len(diff_addr_issues) == 1


@pytest.mark.connectors
def test_renipress_batch_blocks_when_over_5_percent_coordinates_outside_peru(tmp_path):
    rows = [CSV_HEADER]
    # 18 filas validas + 2 filas con ejes invertidos (= 10% > 5%, >= 20 muestras)
    for i in range(1, 19):
        rows.append(_csv_row(f"000020{i:02d}", norte=f"-12.04{i:02d}00", este=f"-77.04{i:02d}00"))
    rows.append(_csv_row("00002019", norte="-77.042800", este="-12.046400"))
    rows.append(_csv_row("00002020", norte="-77.052800", este="-12.056400"))

    csv_path = tmp_path / "renipress_batch_oob.csv"
    csv_path.write_text("\n".join(rows), encoding="utf-8")

    connector = RenipressPndaConnector(offline_csv_path=csv_path)
    meta = connector.fetch_metadata()
    artifact = connector.download_or_collect(meta)
    parsed, parse_issues, fatal = connector.parse_to_staging(artifact)
    validation = connector.validate(artifact, parsed, parse_issues, fatal)

    assert validation.errors_count >= 1
    assert any(
        i.issue_code == "EXCESSIVE_OUT_OF_PERU_COORDINATES" and i.is_blocking_error
        for i in validation.issues
    )
