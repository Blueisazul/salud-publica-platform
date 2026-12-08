"""Pruebas offline y de pipeline del conector controlado SRC-04 Gob.pe/MINSA (F3-04).

Cubre todas las garantias de ADR-09, ADR-11, legal-research.md y robots.txt:
- Cumplimiento estricto de robots.txt (prohibe ?sheet=, &sheet=, /admin/ y exige >= 5 s).
- Validacion de dominio/HTTPS y bloqueo de redirecciones a dominios externos.
- Modo estricto METADATA_AND_LINK (Art. 9.b D.L. N.° 822): sin descarga de PDFs,
  Evidence.raw_payload_json siempre nulo, sidecar de procedencia sin HTML ni PDFs.
- Manejo de datos incompletos, errores HTTP, 304, idempotencia SHA-256, deteccion
  de cambios, duplicados conflictivos, auditoria y cero autopublicacion.
- Prueba real separada y optativa (@pytest.mark.live_source + SANVIA_RUN_LIVE_GOBPE=1).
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
    GobPeMinsaConnector,
    RobotsDisallowedError,
    build_gobpe_minsa_normas_url,
)
from apps.ingestion.connectors.gob_pe_minsa import (
    GOB_PE_MINSA_NORMAS_URL,
    GOB_PE_SOURCE_CODE,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.ingestion.pipeline import StagingIngestionPipeline
from apps.sources.models import Source, SourceResource
from apps.validation.models import ValidationIssue

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"
GOBPE_V1_HTML = FIXTURES_DIR / "gobpe_minsa_normas_v1.html"
GOBPE_V2_HTML = FIXTURES_DIR / "gobpe_minsa_normas_v2_changed.html"


def _create_gobpe_source_resource(code: str = "SRC-04") -> SourceResource:
    source = Source.objects.create(
        code=code,
        name="Gob.pe — MINSA Normas Legales (Metadatos y Enlaces)",
        institution="Ministerio de Salud (MINSA)",
        license_type=Source.LicenseType.ART_9B_DL822,
        redistribution_allowed=False,
        terms_url="https://www.gob.pe/robots.txt",
        active=True,
    )
    return SourceResource.objects.create(
        source=source,
        resource_identifier="gobpe-minsa-normas-legales",
        canonical_url=GOB_PE_MINSA_NORMAS_URL,
        format=SourceResource.Format.HTML,
        expected_frequency="Weekly",
    )


def _mock_gobpe_transport(
    *,
    html_bytes: bytes,
    etag: str = 'W/"gobpe-etag-v1"',
    state: dict | None = None,
) -> httpx.MockTransport:
    ctrl = state if state is not None else {"mode": "ok", "requested_urls": []}

    def handler(request: httpx.Request) -> httpx.Response:
        ctrl.setdefault("requested_urls", []).append(str(request.url))
        if request.url.path == "/robots.txt":
            return httpx.Response(
                200,
                text="User-agent: *\nDisallow: /admin/\nDisallow: /*?sheet=\nDisallow: /*&sheet=\n",
            )
        mode = ctrl.get("mode", "ok")
        if mode == "http_503":
            return httpx.Response(503)
        if mode == "redirect_evil":
            return httpx.Response(302, headers={"Location": "https://evil.invalid/normas"})
        if mode == "redirect_sheet":
            return httpx.Response(
                302,
                headers={"Location": "https://www.gob.pe/institucion/minsa/normas-legales?sheet=2"},
            )
        if request.headers.get("if-none-match") == ctrl.get("etag", etag) and mode != "force_200":
            return httpx.Response(304, headers={"ETag": ctrl.get("etag", etag)})
        active_html = ctrl.get("html_bytes", html_bytes)
        active_etag = ctrl.get("etag", etag)
        return httpx.Response(
            200,
            content=active_html,
            headers={
                "Content-Type": "text/html; charset=utf-8",
                "ETag": active_etag,
            },
        )

    return httpx.MockTransport(handler)


@pytest.mark.connectors
def test_gobpe_robots_guards_block_sheet_and_admin_urls():
    with pytest.raises(RobotsDisallowedError):
        build_gobpe_minsa_normas_url(
            base_url="https://www.gob.pe/institucion/minsa/normas-legales?sheet=2"
        )

    with pytest.raises(RobotsDisallowedError):
        GobPeMinsaConnector(
            offline_html_path=GOBPE_V1_HTML,
            listing_url="https://www.gob.pe/institucion/minsa/normas-legales?filter[type]=20&sheet=3",
        )

    with pytest.raises(RobotsDisallowedError):
        GobPeMinsaConnector(
            offline_html_path=GOBPE_V1_HTML,
            listing_url="https://www.gob.pe/admin/panel",
        )

    valid_url = build_gobpe_minsa_normas_url(
        start_date="2026-12-01",
        end_date="2026-12-07",
        norm_type_id="20",
    )
    assert "sheet=" not in valid_url
    assert "filter%5Bstart_date%5D=2026-12-01" in valid_url

    # Verificar tambien bloqueo directo en PoliteHttpClient de comodines Disallow /*?sheet= y /*&sheet=, HTTPS y dominio
    from apps.ingestion.connectors import DisallowedDomainError

    transport = _mock_gobpe_transport(html_bytes=GOBPE_V1_HTML.read_bytes())
    with GobPeMinsaConnector.build_default_http_client(
        transport=transport,
        sleep_fn=lambda _: None,
    ) as client:
        with pytest.raises(RobotsDisallowedError):
            client.get("https://www.gob.pe/institucion/minsa/normas-legales?sheet=2")
        with pytest.raises(RobotsDisallowedError):
            client.get("https://www.gob.pe/institucion/minsa/normas-legales?filter[type]=20&sheet=3")
        with pytest.raises(RobotsDisallowedError):
            client.get("https://www.gob.pe/admin/panel")
        with pytest.raises(DisallowedDomainError):
            client.get("http://www.gob.pe/institucion/minsa/normas-legales")
        with pytest.raises(DisallowedDomainError):
            client.get("https://cdn.www.gob.pe/uploads/document/file/1/demo.pdf")


@pytest.mark.connectors
def test_gobpe_offline_html_metadata_extraction_incomplete_data_and_invariants(tmp_path):
    connector = GobPeMinsaConnector(
        offline_html_path=GOBPE_V1_HTML,
        artifact_storage_dir=tmp_path / "artifacts",
    )
    meta = connector.fetch_metadata()
    artifact = connector.download_or_collect(meta)
    rows, parse_issues, fatal = connector.parse_to_staging(artifact)
    validation = connector.validate(artifact, rows, parse_issues, fatal)
    report = connector.emit_run_report(artifact, validation)

    assert fatal is None
    assert validation.records_seen == 4  # Incluye tarjeta destacada repetida antes de deduplicar
    assert len(validation.valid_records) == 3  # 9001001 (deduplicada), 9001002, 9001003
    assert validation.errors_count == 0
    assert report.approval_status == "PENDING"
    assert report.details["redistribution_policy"] == "METADATA_AND_LINK"
    assert report.details["pdf_downloaded"] is False
    assert report.details["summary"]["deduped_featured_count"] == 1

    # Sidecar de procedencia escrito sin almacenar HTML ni PDFs
    sidecar = Path(artifact.artifact_path)
    assert sidecar.exists()
    assert sidecar.name.endswith(".provenance.json")
    sidecar_json = json.loads(sidecar.read_text(encoding="utf-8"))
    assert sidecar_json["html_body_stored"] is False
    assert sidecar_json["pdf_downloaded"] is False
    assert sidecar_json["listing_html_sha256"] == artifact.sha256
    assert not list((tmp_path / "artifacts" / GOB_PE_SOURCE_CODE).glob("*.pdf"))
    assert not list((tmp_path / "artifacts" / GOB_PE_SOURCE_CODE).glob("*.html"))

    by_id = {rec.external_record_id: rec for rec in validation.valid_records}
    rm = by_id["gobpe-minsa-9001001"].normalized_data
    assert rm["document_type"] == "RM"
    assert rm["published_at"] == "2026-12-02"
    assert rm["official_url"] == "https://www.gob.pe/institucion/minsa/normas-legales/9001001-901-2026-minsa"
    assert rm["pdf_url"].startswith("https://cdn.www.gob.pe/")
    assert rm["pdf_downloaded"] is False
    assert rm["validity_status"] == "NO_VERIFICADA"
    assert rm["publication_status"] == "NO_PUBLICADO"
    assert rm["processing_status"] == "ENCONTRADO"
    assert rm["review_status"] == "PENDIENTE_REVISION"
    assert rm["is_publicly_visible"] is False

    # Tarjeta con datos incompletos (9001003): aceptada con advertencias explicitas
    issue_codes = {i.issue_code for i in validation.issues}
    assert {"UNMAPPED_DOCUMENT_TYPE", "MISSING_PUBLISHED_DATE", "MISSING_PDF_LINK"}.issubset(
        issue_codes
    )


@pytest.mark.connectors
def test_gobpe_html_structure_errors_encoding_and_conflicting_duplicates(tmp_path):
    empty_html = tmp_path / "empty.html"
    empty_html.write_text("   ", encoding="utf-8")
    c_empty = GobPeMinsaConnector(offline_html_path=empty_html)
    _, issues_e, fatal_e = c_empty.parse_to_staging(c_empty.download_or_collect(c_empty.fetch_metadata()))
    assert fatal_e is not None and issues_e[0].issue_code == "EMPTY_FILE"

    bad_enc = tmp_path / "bad_enc.html"
    bad_enc.write_bytes(b"\xff\xfe\x80")
    c_enc = GobPeMinsaConnector(offline_html_path=bad_enc)
    _, issues_enc, fatal_enc = c_enc.parse_to_staging(c_enc.download_or_collect(c_enc.fetch_metadata()))
    assert fatal_enc is not None and issues_enc[0].issue_code == "INVALID_ENCODING"

    no_cards = tmp_path / "no_cards.html"
    no_cards.write_text("<html><body><p>Sin normas</p></body></html>", encoding="utf-8")
    c_nc = GobPeMinsaConnector(offline_html_path=no_cards)
    _, issues_nc, fatal_nc = c_nc.parse_to_staging(c_nc.download_or_collect(c_nc.fetch_metadata()))
    assert fatal_nc is not None and issues_nc[0].issue_code == "HTML_STRUCTURE_MISMATCH"

    # Duplicado conflictivo (mismo ID numerico con titulo distinto) + PDF de dominio externo invalido
    conflict_html = tmp_path / "conflict.html"
    conflict_html.write_text(
        """
        <html><body><ol>
          <li class="scrollable__item">
            <h3><a href="/institucion/minsa/normas-legales/7001-001-2026-minsa">Resolución Ministerial N.° 001-2026-MINSA</a></h3>
            <time datetime="2026-12-01">1 dic</time>
          </li>
          <li class="scrollable__item">
            <h3><a href="/institucion/minsa/normas-legales/7001-001-2026-minsa">Resolución Ministerial N.° 001-2026-MINSA ALTERADA</a></h3>
            <time datetime="2026-12-01">1 dic</time>
          </li>
          <li class="scrollable__item">
            <h3><a href="/institucion/minsa/normas-legales/7002-002-2026-minsa">Resolución Ministerial N.° 002-2026-MINSA</a></h3>
            <a href="https://untrusted.invalid/fake.pdf">Descargar</a>
            <time datetime="fecha-invalida">x</time>
          </li>
        </ol></body></html>
        """,
        encoding="utf-8",
    )
    c_conf = GobPeMinsaConnector(offline_html_path=conflict_html)
    art = c_conf.download_or_collect(c_conf.fetch_metadata())
    rows, p_issues, fatal = c_conf.parse_to_staging(art)
    val = c_conf.validate(art, rows, p_issues, fatal)
    assert fatal is None
    assert len(val.valid_records) == 1  # Solo primera 7001 pasa
    assert val.errors_count == 2  # duplicado conflictivo + PDF externo no permitido
    codes = {i.issue_code for i in val.issues}
    assert {"DUPLICATE_NORM_ID", "SCHEMA_VALIDATION_ERROR"}.issubset(codes)


@pytest.mark.idempotency
@pytest.mark.django_db
def test_gobpe_full_pipeline_304_changes_rate_limit_errors_and_no_raw_payload(tmp_path):
    resource = _create_gobpe_source_resource()
    pipeline = StagingIngestionPipeline()
    artifact_dir = tmp_path / "gobpe_artifacts"

    v1_bytes = GOBPE_V1_HTML.read_bytes()
    v2_bytes = GOBPE_V2_HTML.read_bytes()
    state: dict = {
        "mode": "ok",
        "html_bytes": v1_bytes,
        "etag": 'W/"gobpe-v1"',
        "requested_urls": [],
    }
    sleeps: list[float] = []
    clock = {"t": 100.0}

    def fake_now() -> float:
        return clock["t"]

    def fake_sleep(seconds: float) -> None:
        sleeps.append(seconds)
        clock["t"] += seconds

    transport = _mock_gobpe_transport(html_bytes=v1_bytes, state=state)
    with GobPeMinsaConnector.build_default_http_client(
        transport=transport,
        max_retries=2,
        base_backoff_seconds=0.01,
        sleep_fn=fake_sleep,
        time_fn=fake_now,
    ) as client:
        connector = GobPeMinsaConnector(
            http_client=client,
            artifact_storage_dir=artifact_dir,
        )

        # 1. Primera ejecucion -> COMPLETED, Evidence.raw_payload_json=None, cero publicacion
        out1 = pipeline.execute(resource, connector, actor_id="test-gobpe")
        assert out1.run.run_status == IngestionRun.RunStatus.COMPLETED
        assert out1.run.approval_status == IngestionRun.ApprovalStatus.PENDING
        assert out1.evidences_created == 3
        assert out1.run.records_changed == 3
        assert all(ev.raw_payload_json is None for ev in out1.run.evidences.all())
        assert Document.objects.count() == 0
        assert Establishment.objects.count() == 0
        # Nunca debe haber solicitado ningun PDF de cdn.www.gob.pe
        assert not any("cdn.www.gob.pe" in u for u in state["requested_urls"])

        # 2. HTTP 304 Not Modified -> NO_CHANGES, retardo >= 5 s aplicado en gob.pe
        out_304 = pipeline.execute(resource, connector, actor_id="test-gobpe")
        assert out_304.run.run_status == IngestionRun.RunStatus.NO_CHANGES
        assert out_304.evidences_created == 0
        assert Evidence.objects.count() == 3
        assert any(s >= 5.0 for s in sleeps)

        # 3. HTTP 200 con token CSRF dinamico distinto pero mismas normas -> mismo SHA-256 canonico -> NO_CHANGES
        state["mode"] = "force_200"
        state["html_bytes"] = v1_bytes.replace(
            b"</head>",
            b'<meta name="csrf-token" content="dynamic-per-request-token-999"></head>',
        )
        out_same_sha = pipeline.execute(resource, connector, actor_id="test-gobpe")
        assert out_same_sha.run.run_status == IngestionRun.RunStatus.NO_CHANGES
        assert out_same_sha.evidences_created == 0

        # 4. Cambio en listado (v2) -> nuevo SHA-256, records_changed=1
        state["mode"] = "ok"
        state["html_bytes"] = v2_bytes
        state["etag"] = 'W/"gobpe-v2"'
        out_v2 = pipeline.execute(resource, connector, actor_id="test-gobpe")
        assert out_v2.run.run_status == IngestionRun.RunStatus.COMPLETED
        assert out_v2.run.resource_hash_sha256 != out1.run.resource_hash_sha256
        assert out_v2.run.records_changed == 1
        assert out_v2.evidences_created == 3
        assert all(ev.raw_payload_json is None for ev in out_v2.run.evidences.all())

        # 5. Error HTTP 503 -> FAILED + AuditEvent
        state["mode"] = "http_503"
        out_503 = pipeline.execute(resource, connector, actor_id="test-gobpe")
        assert out_503.run.run_status == IngestionRun.RunStatus.FAILED
        assert AuditEvent.objects.filter(
            ingestion_run=out_503.run, event_type="INGESTION_FAILED"
        ).exists()

        # 6. Redireccion a dominio no autorizado -> bloqueada
        state["mode"] = "redirect_evil"
        out_redir = pipeline.execute(resource, connector, actor_id="test-gobpe")
        assert out_redir.run.run_status == IngestionRun.RunStatus.FAILED
        assert "Dominio no autorizado" in (out_redir.report.fatal_error or "")

        # 7. Redireccion hacia ?sheet=2 prohibido por robots.txt -> bloqueada
        state["mode"] = "redirect_sheet"
        out_sheet = pipeline.execute(resource, connector, actor_id="test-gobpe")
        assert out_sheet.run.run_status == IngestionRun.RunStatus.FAILED
        assert "sheet" in (out_sheet.report.fatal_error or "").lower()

        assert Document.objects.count() == 0
        assert ValidationIssue.objects.filter(issue_code="COLLECTION_ERROR").count() == 3


@pytest.mark.live_source
@pytest.mark.skipif(
    os.environ.get("SANVIA_RUN_LIVE_GOBPE", "").strip() != "1",
    reason=(
        "Prueba explicita de consulta real SRC-04 Gob.pe/MINSA desactivada por defecto "
        "(definir SANVIA_RUN_LIVE_GOBPE=1 para ejecutar fuera de CI)."
    ),
)
@pytest.mark.django_db
def test_live_gobpe_minsa_controlled_metadata_staging(tmp_path):
    """Prueba explicita y controlada de metadatos/enlaces contra www.gob.pe (nunca en CI)."""
    resource = _create_gobpe_source_resource(code="SRC-04-LIVE")
    pipeline = StagingIngestionPipeline()
    with GobPeMinsaConnector.build_default_http_client() as client:
        connector = GobPeMinsaConnector(
            http_client=client,
            artifact_storage_dir=tmp_path / "live_gobpe",
        )
        out1 = pipeline.execute(resource, connector, actor_id="live-test-gobpe")
        assert out1.run.run_status in {
            IngestionRun.RunStatus.COMPLETED,
            IngestionRun.RunStatus.PARTIAL_ERROR,
        }
        assert out1.run.approval_status == IngestionRun.ApprovalStatus.PENDING
        assert out1.evidences_created > 0
        assert all(ev.raw_payload_json is None for ev in out1.run.evidences.all())
        assert Document.objects.count() == 0

        out2 = pipeline.execute(resource, connector, actor_id="live-test-gobpe")
        assert out2.run.run_status == IngestionRun.RunStatus.NO_CHANGES
        assert out2.evidences_created == 0
