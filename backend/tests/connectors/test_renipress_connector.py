"""Pruebas offline y de pipeline del conector real SRC-01 RENIPRESS (F3-03).

Cubre todos los escenarios requeridos por ADR-04 / ADR-09 / ADR-11:
- Verificacion DCAT XML, licencia ODC-By y lista blanca de dominios/HTTPS.
- Lectura CSV con ';' y UTF-8 BOM, validacion de cabecera, codificacion y filas malformadas.
- Normalizacion no destructiva (conserva crudo + normalizado, excluye IMAGEN_1..3).
- Discrepancia historica NORTE=Latitud / ESTE=Longitud sin intercambio silencioso ni auto-verificacion.
- Deteccion de clusteres multi-UBIGEO, identificadores invalidos y duplicados COD_IPRESS.
- Pipeline StagingIngestionPipeline completo: 1a ejecucion, sin cambios (SHA-256 y HTTP 304),
  recurso modificado, descarga interrumpida, CSV malformado, duplicados, validacion fallida,
  errores de red/reintentos, aislamiento total de catalogo ciudadano y preservacion de artefactos.
- Prueba de adquisicion real separada bajo @pytest.mark.live_source (opt-in explicito).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import httpx
import pytest

from apps.audit.models import AuditEvent
from apps.documents.models import Document
from apps.establishments.models import Establishment
from apps.ingestion.connectors import (
    DisallowedDomainError,
    IncompleteDownloadError,
    LicenseVerificationError,
    MetadataVerificationError,
    PoliteHttpClient,
    RenipressPndaConnector,
    parse_renipress_dcat_xml,
    verify_pnda_odc_by_license_html,
)
from apps.ingestion.connectors.renipress import (
    EXCLUDED_IMAGE_COLUMNS,
    RENIPRESS_DATASET_URL,
    RENIPRESS_DCAT_XML_URL,
    RENIPRESS_SOURCE_CODE,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.ingestion.pipeline import StagingIngestionPipeline
from apps.sources.models import Source, SourceResource
from apps.validation.models import ValidationIssue

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"
RENIPRESS_V1_CSV = FIXTURES_DIR / "renipress_synthetic_v1.csv"
RENIPRESS_V2_CSV = FIXTURES_DIR / "renipress_synthetic_v2_changed.csv"
RENIPRESS_DCAT_XML = FIXTURES_DIR / "renipress_synthetic_dcat.xml"
RENIPRESS_DATASET_HTML = FIXTURES_DIR / "renipress_synthetic_dataset.html"


def _create_renipress_source_resource(code: str = "SRC-01") -> SourceResource:
    source = Source.objects.create(
        code=code,
        name="RENIPRESS — Ficha activa PNDA (Test)",
        institution="SUSALUD",
        license_type=Source.LicenseType.ODC_BY,
        redistribution_allowed=True,
        terms_url=RENIPRESS_DATASET_URL,
        active=True,
    )
    return SourceResource.objects.create(
        source=source,
        resource_identifier="renipress-pnda-csv",
        canonical_url=RENIPRESS_DCAT_XML_URL,
        format=SourceResource.Format.CSV,
        expected_frequency="Monthly",
    )


def _mock_pnda_transport(
    *,
    csv_bytes: bytes,
    dcat_bytes: bytes | None = None,
    html_text: str | None = None,
    etag: str = '"renipress-etag-v1"',
    last_modified: str = "Mon, 30 Nov 2026 15:19:45 GMT",
    state: dict | None = None,
) -> httpx.MockTransport:
    dcat_payload = dcat_bytes if dcat_bytes is not None else RENIPRESS_DCAT_XML.read_bytes()
    html_payload = html_text if html_text is not None else RENIPRESS_DATASET_HTML.read_text(encoding="utf-8")
    ctrl = state if state is not None else {"mode": "ok", "attempts": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nCrawl-delay: 10\nAllow: /\n")
        if path.endswith(".xml"):
            if ctrl.get("mode") == "dcat_503":
                return httpx.Response(503)
            return httpx.Response(200, content=dcat_payload, headers={"Content-Type": "application/xml"})
        if path.endswith("renipress"):
            return httpx.Response(200, text=html_payload, headers={"Content-Type": "text/html; charset=utf-8"})
        if path.endswith(".csv"):
            ctrl["attempts"] = ctrl.get("attempts", 0) + 1
            mode = ctrl.get("mode", "ok")
            if mode == "network_503":
                return httpx.Response(503)
            if mode == "timeout":
                raise httpx.ReadTimeout("simulated network timeout")
            if mode == "redirect_evil":
                return httpx.Response(302, headers={"Location": "https://evil.invalid/hijack.csv"})
            if mode == "interrupted":
                # Declara 5000 bytes en Content-Length pero entrega menos -> descarga incompleta
                return httpx.Response(
                    200,
                    content=csv_bytes[:80],
                    headers={
                        "Content-Type": "application/octet-stream",
                        "Content-Length": str(len(csv_bytes) + 5000),
                        "ETag": etag,
                    },
                )
            if request.headers.get("if-none-match") == etag and mode != "force_200":
                return httpx.Response(
                    304,
                    headers={"ETag": etag, "Last-Modified": last_modified},
                )
            active_bytes = ctrl.get("csv_bytes", csv_bytes)
            active_etag = ctrl.get("etag", etag)
            return httpx.Response(
                200,
                content=active_bytes,
                headers={
                    "Content-Type": "application/octet-stream",
                    "Content-Length": str(len(active_bytes)),
                    "ETag": active_etag,
                    "Last-Modified": last_modified,
                },
            )
        return httpx.Response(404)

    return httpx.MockTransport(handler)


@pytest.mark.connectors
def test_renipress_dcat_xml_and_license_verification():
    dataset_info, latest = parse_renipress_dcat_xml(RENIPRESS_DCAT_XML.read_bytes())
    assert dataset_info["dataset_id"] == "1e0be7ce-922c-4a84-a434-619d7d9987f9"
    assert dataset_info["distributions_csv_count"] == 2
    assert latest.resource_id == "cb96af10"
    assert latest.download_url.endswith("RENIPRESS_30-11-2026.csv")

    # Dataset legado (ID diferente) debe rechazarse
    wrong_xml = RENIPRESS_DCAT_XML.read_text(encoding="utf-8").replace(
        "1e0be7ce-922c-4a84-a434-619d7d9987f9",
        "6a7b4b5a-edf1-43c6-84dd-1e4fe0294de4",
    ).encode("utf-8")
    with pytest.raises(MetadataVerificationError):
        parse_renipress_dcat_xml(wrong_xml)

    # Distribucion apuntando a dominio no autorizado debe rechazarse
    evil_xml = RENIPRESS_DCAT_XML.read_text(encoding="utf-8").replace(
        "https://www.datosabiertos.gob.pe/sites/default/files/RENIPRESS_30-11-2026.csv",
        "https://untrusted.invalid/RENIPRESS_30-11-2026.csv",
    ).encode("utf-8")
    with pytest.raises(DisallowedDomainError):
        parse_renipress_dcat_xml(evil_xml)

    # Verificacion de licencia ODC-By con BeautifulSoup4
    lic = verify_pnda_odc_by_license_html(RENIPRESS_DATASET_HTML.read_text(encoding="utf-8"))
    assert lic["verified"] is True
    assert lic["license_type"] == "ODC_BY"

    with pytest.raises(LicenseVerificationError):
        verify_pnda_odc_by_license_html("<html><body><p>Derechos Reservados</p></body></html>")


@pytest.mark.connectors
def test_renipress_csv_normalization_excludes_images_and_preserves_raw_values(tmp_path):
    # Garantizar exactamente un BOM UTF-8 (independiente de normalizacion de editores/Git)
    raw_no_bom = RENIPRESS_V1_CSV.read_bytes().removeprefix(b"\xef\xbb\xbf")
    bom_csv = tmp_path / "renipress_bom.csv"
    bom_csv.write_bytes(b"\xef\xbb\xbf" + raw_no_bom)

    connector = RenipressPndaConnector(
        offline_csv_path=bom_csv,
        offline_dcat_xml_path=RENIPRESS_DCAT_XML,
        artifact_storage_dir=tmp_path / "artifacts",
    )
    meta = connector.fetch_metadata()
    artifact = connector.download_or_collect(meta)
    rows, parse_issues, fatal = connector.parse_to_staging(artifact)
    validation = connector.validate(artifact, rows, parse_issues, fatal)
    report = connector.emit_run_report(artifact, validation)

    assert fatal is None
    assert validation.records_seen == 4
    assert len(validation.valid_records) == 4
    assert validation.errors_count == 0
    assert report.approval_status == "PENDING"

    # Verificar archivo conservado y sidecar JSON fuera de Git
    preserved = Path(artifact.artifact_path)
    assert preserved.exists()
    sidecars = list((tmp_path / "artifacts" / RENIPRESS_SOURCE_CODE).glob("*.evidence.json"))
    assert len(sidecars) == 1
    sidecar_data = json.loads(sidecars[0].read_text(encoding="utf-8"))
    assert sidecar_data["sha256"] == artifact.sha256
    assert sidecar_data["size_bytes"] == artifact.size_bytes
    assert sidecar_data["source_code"] == "SRC-01"

    by_id = {rec.external_record_id: rec for rec in validation.valid_records}

    # Registro 00000101: conserva valores originales, normaliza '.0', excluye IMAGEN_1..3, NO marca verificado
    rec1 = by_id["00000101"]
    assert not any(col in rec1.raw_payload for col in EXCLUDED_IMAGE_COLUMNS)
    assert rec1.normalized_data["cod_ipress_raw"] == "00000101"
    assert rec1.normalized_data["name_raw"] == "CENTRO DE SALUD SINTETICO LIMA CENTRO"
    assert rec1.normalized_data["address_raw"] == "AV. SINTETICA 100"
    assert rec1.normalized_data["co_disa_raw"] == "25.0"
    assert rec1.normalized_data["co_disa_normalized"] == "25"
    assert rec1.normalized_data["sector_type"] == "PUBLICO"
    assert rec1.normalized_data["activity_start_date"] == "1995-01-01"
    assert rec1.normalized_data["is_publicly_visible"] is False
    coords1 = rec1.normalized_data["coordinates"]
    assert coords1["raw_norte_lat"] == "-12.0463740"
    assert coords1["raw_este_lon"] == "-77.0427930"
    assert coords1["confidence_state"] == "DECLARADA_EN_PERU"
    assert coords1["geo_verified"] is False
    assert coords1["ign_polygon_validated"] is False
    assert coords1["is_mappable"] is False

    # Registro 00000102: CATEGORIA='0' -> SIN_CATEGORIA, TELEFONO='NO TIENE' placeholder, sin coords
    rec2 = by_id["00000102"]
    assert rec2.normalized_data["category_raw"] == "0"
    assert rec2.normalized_data["category_normalized"] == "SIN_CATEGORIA"
    assert rec2.normalized_data["phone_raw"] == "NO TIENE"
    assert rec2.normalized_data["phone_normalized"] == ""
    assert rec2.normalized_data["phone_is_placeholder"] is True
    assert rec2.normalized_data["coordinates"]["confidence_state"] == "SIN_COORDENADAS"

    # Estados cerrados/baja mapeados correctamente
    assert by_id["00000103"].normalized_data["operational_status"] == "CIERRE_TEMPORAL"
    assert by_id["00000104"].normalized_data["operational_status"] == "BAJA_DEFINITIVA"


@pytest.mark.connectors
def test_renipress_coordinates_discrepancy_clusters_and_invalid_rows(tmp_path):
    header = RENIPRESS_V1_CSV.read_text(encoding="utf-8").splitlines()[0]
    bad_rows_csv = tmp_path / "renipress_edge_cases.csv"
    bad_rows_csv.write_text(
        "\n".join(
            [
                header,
                # 1. Coordenadas intercambiadas (NORTE=-77.04, ESTE=-12.04) -> FUERA_DE_PERU (NUNCA intercambiar!)
                "MINSA;00000201;CENTRO COORD INVERTIDAS;CENTROS DE SALUD;SIN INTERNAMIENTO;LIMA;LIMA;LIMA;150101;AV 1;;;;;;;;;I-3;01-5550001;08-20;2020-01-01 00:00:00;ACTIVO;-77.0427930;-12.0463740;;;;;;",
                # 2. Coordenada nula (0, 0) -> COORDENADA_INVALIDA
                "MINSA;00000202;CENTRO COORD CERO;CENTROS DE SALUD;SIN INTERNAMIENTO;LIMA;LIMA;LIMA;150101;AV 2;;;;;;;;;I-3;01-5550002;08-20;fecha-mala;ACTIVO;0;0;;;;;;",
                # 3 y 4. Cluster multi-UBIGEO compartiendo exactamente (-12.05, -77.04)
                "MINSA;00000203;CENTRO CLUSTER A;CENTROS DE SALUD;SIN INTERNAMIENTO;LIMA;LIMA;LIMA;150101;AV 3;;;;;;;;;I-3;01-5550003;08-20;2020-01-01 00:00:00;ACTIVO;-12.0500;-77.0400;;;;;;",
                "MINSA;00000204;CENTRO CLUSTER B;CENTROS DE SALUD;SIN INTERNAMIENTO;LIMA;LIMA;ANCON;150102;AV 4;;;;;;;;;I-3;01-5550004;08-20;2020-01-01 00:00:00;ACTIVO;-12.0500;-77.0400;;;;;;",
                # 5. Duplicado de COD_IPRESS (00000203) -> DUPLICATE_COD_IPRESS
                "MINSA;00000203;CENTRO DUPLICADO;CENTROS DE SALUD;SIN INTERNAMIENTO;LIMA;LIMA;LIMA;150101;AV 5;;;;;;;;;I-3;01-5550005;08-20;2020-01-01 00:00:00;ACTIVO;-12.0600;-77.0500;;;;;;",
                # 6. COD_IPRESS vacio -> SCHEMA_VALIDATION_ERROR (nunca valido)
                "MINSA;;CENTRO SIN ID;CENTROS DE SALUD;SIN INTERNAMIENTO;LIMA;LIMA;LIMA;150101;AV 6;;;;;;;;;I-3;01-5550006;08-20;2020-01-01 00:00:00;ACTIVO;-12.0700;-77.0600;;;;;;",
                # 7. UBIGEO invalido (prefijo 99) -> SCHEMA_VALIDATION_ERROR
                "MINSA;00000207;CENTRO UBIGEO MALO;CENTROS DE SALUD;SIN INTERNAMIENTO;LIMA;LIMA;LIMA;990101;AV 7;;;;;;;;;I-3;01-5550007;08-20;2020-01-01 00:00:00;ACTIVO;-12.0800;-77.0700;;;;;;",
                # 8. Fila malformada (truncada) -> MALFORMED_CSV_ROW
                "MINSA;00000208;FILA TRUNCADA",
            ]
        ),
        encoding="utf-8",
    )

    connector = RenipressPndaConnector(offline_csv_path=bad_rows_csv)
    meta = connector.fetch_metadata()
    artifact = connector.download_or_collect(meta)
    rows, parse_issues, fatal = connector.parse_to_staging(artifact)
    validation = connector.validate(artifact, rows, parse_issues, fatal)

    assert fatal is None
    assert validation.records_seen == 8
    assert len(validation.valid_records) == 4  # 00000201..00000204
    assert validation.errors_count == 4  # duplicado + sin ID + ubigeo malo + fila truncada

    issue_codes = {i.issue_code for i in validation.issues}
    assert {
        "FUERA_DE_PERU",
        "COORDENADA_INVALIDA",
        "INVALID_ACTIVITY_START_DATE",
        "COORDINATE_CLUSTER_MULTI_UBIGEO",
        "DUPLICATE_COD_IPRESS",
        "SCHEMA_VALIDATION_ERROR",
        "MALFORMED_CSV_ROW",
    }.issubset(issue_codes)

    by_id = {r.external_record_id: r for r in validation.valid_records}
    # Confirmar que las coordenadas invertidas NO fueron intercambiadas
    assert by_id["00000201"].normalized_data["coordinates"]["raw_norte_lat"] == "-77.0427930"
    assert by_id["00000201"].normalized_data["coordinates"]["confidence_state"] == "FUERA_DE_PERU"
    # Confirmar que el cluster multi-UBIGEO paso a INCONSISTENCIA_TERRITORIAL
    assert by_id["00000203"].normalized_data["coordinates"]["confidence_state"] == "INCONSISTENCIA_TERRITORIAL"
    assert by_id["00000204"].normalized_data["coordinates"]["confidence_state"] == "INCONSISTENCIA_TERRITORIAL"
    assert by_id["00000203"].normalized_data["coordinates"]["is_mappable"] is False


@pytest.mark.connectors
def test_renipress_invalid_encoding_and_wrong_delimiter(tmp_path):
    bad_enc = tmp_path / "bad_enc.csv"
    bad_enc.write_bytes(b"\xff\xfe\x80\x81")
    conn_enc = RenipressPndaConnector(offline_csv_path=bad_enc)
    meta = conn_enc.fetch_metadata()
    art = conn_enc.download_or_collect(meta)
    rows, issues, fatal = conn_enc.parse_to_staging(art)
    assert fatal is not None
    assert issues[0].issue_code == "INVALID_ENCODING"

    comma_csv = tmp_path / "wrong_delim.csv"
    comma_csv.write_text("COD_IPRESS,NOMBRE,UBIGEO\n00000101,TEST,150101\n", encoding="utf-8")
    conn_delim = RenipressPndaConnector(offline_csv_path=comma_csv)
    meta2 = conn_delim.fetch_metadata()
    art2 = conn_delim.download_or_collect(meta2)
    rows2, issues2, fatal2 = conn_delim.parse_to_staging(art2)
    assert fatal2 is not None
    assert issues2[0].issue_code == "INVALID_CSV_DELIMITER"


@pytest.mark.idempotency
@pytest.mark.django_db
def test_renipress_full_pipeline_scenarios_304_changes_interruption_and_errors(tmp_path):
    resource = _create_renipress_source_resource()
    pipeline = StagingIngestionPipeline()
    artifact_dir = tmp_path / "raw_artifacts"

    v1_bytes = RENIPRESS_V1_CSV.read_bytes()
    v2_bytes = RENIPRESS_V2_CSV.read_bytes()
    state: dict = {"mode": "ok", "csv_bytes": v1_bytes, "etag": '"etag-nov-2026"', "attempts": 0}
    transport = _mock_pnda_transport(csv_bytes=v1_bytes, state=state)

    with RenipressPndaConnector.build_default_http_client(
        transport=transport,
        max_retries=2,
        base_backoff_seconds=0.01,
        default_min_delay_seconds=0.0,
        sleep_fn=lambda _: None,
    ) as client:
        connector = RenipressPndaConnector(
            http_client=client,
            artifact_storage_dir=artifact_dir,
            verify_license_page=True,
        )

        # 1. Primera ejecucion real simulada -> COMPLETED, approval_status=PENDING, cero publicacion
        out1 = pipeline.execute(resource, connector, actor_id="test-renipress")
        assert out1.run.run_status == IngestionRun.RunStatus.COMPLETED
        assert out1.run.approval_status == IngestionRun.ApprovalStatus.PENDING
        assert out1.run.records_seen == 4
        assert out1.run.records_changed == 4
        assert out1.evidences_created == 4
        assert out1.run.http_etag == '"etag-nov-2026"'
        assert len(out1.run.resource_hash_sha256) == 64
        assert Establishment.objects.count() == 0
        assert Document.objects.count() == 0
        stored_csvs = list((artifact_dir / "SRC-01").glob("*.csv"))
        assert len(stored_csvs) == 1

        # 2. Respuesta HTTP 304 -> NO_CHANGES sin duplicar Evidence ni archivos
        out_304 = pipeline.execute(resource, connector, actor_id="test-renipress")
        assert out_304.run.run_status == IngestionRun.RunStatus.NO_CHANGES
        assert out_304.evidences_created == 0
        assert Evidence.objects.count() == 4
        assert len(list((artifact_dir / "SRC-01").glob("*.csv"))) == 1

        # 3. Segunda ejecucion con HTTP 200 pero mismo contenido (mismo SHA-256) -> NO_CHANGES
        state["mode"] = "force_200"
        out_same_sha = pipeline.execute(resource, connector, actor_id="test-renipress")
        assert out_same_sha.run.run_status == IngestionRun.RunStatus.NO_CHANGES
        assert out_same_sha.evidences_created == 0
        assert Evidence.objects.count() == 4

        # 4. Recurso modificado (v2) -> nuevo SHA-256, records_changed=1, conserva evidencia v1 y CSV v1
        state["mode"] = "ok"
        state["csv_bytes"] = v2_bytes
        state["etag"] = '"etag-dic-2026"'
        out_v2 = pipeline.execute(resource, connector, actor_id="test-renipress")
        assert out_v2.run.run_status == IngestionRun.RunStatus.COMPLETED
        assert out_v2.run.resource_hash_sha256 != out1.run.resource_hash_sha256
        assert out_v2.run.records_changed == 1
        assert out_v2.evidences_created == 4
        assert len(list((artifact_dir / "SRC-01").glob("*.csv"))) == 2
        ev_v1 = Evidence.objects.get(ingestion_run=out1.run, external_record_id="00000101")
        assert ev_v1.raw_payload_json["NOMBRE"] == "CENTRO DE SALUD SINTETICO LIMA CENTRO"

        # 5. Descarga interrumpida (Content-Length mismatch) -> FAILED + sin archivos .part residuales
        state["mode"] = "interrupted"
        out_interrupted = pipeline.execute(resource, connector, actor_id="test-renipress")
        assert out_interrupted.run.run_status == IngestionRun.RunStatus.FAILED
        assert out_interrupted.evidences_created == 0
        assert not list((artifact_dir / "SRC-01").glob("*.part"))
        assert ValidationIssue.objects.filter(
            ingestion_run=out_interrupted.run, issue_code="COLLECTION_ERROR"
        ).exists()

        # 6. Error de red (503 persistente) -> FAILED + AuditEvent
        state["mode"] = "network_503"
        out_503 = pipeline.execute(resource, connector, actor_id="test-renipress")
        assert out_503.run.run_status == IngestionRun.RunStatus.FAILED
        assert AuditEvent.objects.filter(
            ingestion_run=out_503.run, event_type="INGESTION_FAILED"
        ).exists()

        # 7. Redireccion a dominio no autorizado -> bloqueada -> FAILED
        state["mode"] = "redirect_evil"
        out_redirect = pipeline.execute(resource, connector, actor_id="test-renipress")
        assert out_redirect.run.run_status == IngestionRun.RunStatus.FAILED
        assert "Dominio no autorizado" in (out_redirect.report.fatal_error or "")

        # Invariante global: cero registros en catalogo ciudadano tras los 7 escenarios
        assert Establishment.objects.count() == 0


@pytest.mark.live_source
@pytest.mark.skipif(
    os.environ.get("SANVIA_RUN_LIVE_RENIPRESS", "").strip() != "1",
    reason=(
        "Prueba explicita de adquisicion real SRC-01 RENIPRESS desactivada por defecto "
        "(definir SANVIA_RUN_LIVE_RENIPRESS=1 para ejecutar fuera de CI)."
    ),
)
@pytest.mark.django_db
def test_live_renipress_controlled_staging_acquisition(tmp_path):
    """Prueba explicita y controlada contra PNDA oficial (nunca automatica en CI)."""
    resource = _create_renipress_source_resource(code="SRC-01-LIVE")
    pipeline = StagingIngestionPipeline()
    artifact_dir = tmp_path / "live_artifacts"

    with RenipressPndaConnector.build_default_http_client() as client:
        connector = RenipressPndaConnector(
            http_client=client,
            artifact_storage_dir=artifact_dir,
            verify_license_page=True,
        )
        out1 = pipeline.execute(resource, connector, actor_id="live-test-renipress")
        assert out1.run.run_status in {
            IngestionRun.RunStatus.COMPLETED,
            IngestionRun.RunStatus.PARTIAL_ERROR,
        }
        assert out1.run.approval_status == IngestionRun.ApprovalStatus.PENDING
        assert out1.run.records_seen > 30000
        assert len(out1.run.resource_hash_sha256) == 64
        assert Establishment.objects.count() == 0

        # Idempotencia real inmediata (HTTP 304 o mismo SHA-256)
        out2 = pipeline.execute(resource, connector, actor_id="live-test-renipress")
        assert out2.run.run_status == IngestionRun.RunStatus.NO_CHANGES
        assert out2.evidences_created == 0
