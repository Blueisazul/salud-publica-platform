"""Pruebas de comprobacion basica de frescura de fuentes (ADR-09 / DEC-14)."""

from __future__ import annotations

import json
from datetime import timedelta
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.ingestion.freshness import (
    DEFAULT_RENIPRESS_MAX_STALE_DAYS,
    FreshnessStatus,
    SourceFreshnessChecker,
)
from apps.ingestion.models import IngestionRun
from apps.sources.models import Source, SourceResource


def _make_resource(code: str = "SRC-01", identifier: str = "renipress-pnda-csv") -> SourceResource:
    source, _ = Source.objects.get_or_create(
        code=code,
        defaults={
            "name": f"Fuente {code}",
            "institution": "SUSALUD" if code == "SRC-01" else "MINSA",
            "license_type": Source.LicenseType.ODC_BY
            if code == "SRC-01"
            else Source.LicenseType.ART_9B_DL822,
            "redistribution_allowed": code == "SRC-01",
            "active": True,
        },
    )
    return SourceResource.objects.create(
        source=source,
        resource_identifier=identifier,
        canonical_url=f"https://example.invalid/{identifier}",
        format=SourceResource.Format.CSV if code == "SRC-01" else SourceResource.Format.HTML,
    )


@pytest.mark.idempotency
@pytest.mark.django_db
def test_freshness_checker_distinguishes_never_fetched_fresh_unchanged_stale_and_failed():
    now = timezone.now()
    checker = SourceFreshnessChecker()
    assert DEFAULT_RENIPRESS_MAX_STALE_DAYS == 40

    # 1. Fuente nunca consultada -> NEVER_FETCHED (sin falsa alerta de desactualizacion)
    res_never = _make_resource("SRC-01", "renipress-never")
    r_never = checker.evaluate_resource(res_never, now=now)
    assert r_never.status == FreshnessStatus.NEVER_FETCHED
    assert r_never.is_stale_alert is False
    assert r_never.is_failure_alert is False

    # 2. Fuente dentro del umbral (20 dias <= 40) -> FRESH
    res_fresh = _make_resource("SRC-01", "renipress-fresh")
    t_20d = now - timedelta(days=20)
    IngestionRun.objects.create(
        source_resource=res_fresh,
        started_at=t_20d,
        finished_at=t_20d,
        extraction_method="RENIPRESS_PNDA_DCAT_CSV_STREAM",
        resource_hash_sha256="a" * 64,
        run_status=IngestionRun.RunStatus.COMPLETED,
        validation_status=IngestionRun.ValidationStatus.PASSED,
    )
    r_fresh = checker.evaluate_resource(res_fresh, now=now)
    assert r_fresh.status == FreshnessStatus.FRESH
    assert r_fresh.is_stale_alert is False
    assert r_fresh.is_failure_alert is False
    assert 19.9 <= r_fresh.days_since_last_content_change <= 20.1

    # 3. Fuente sin cambios recientes pero dentro del umbral (ultimo hash hace 30 dias + NO_CHANGES hoy)
    res_unchanged = _make_resource("SRC-01", "renipress-unchanged")
    t_30d = now - timedelta(days=30)
    IngestionRun.objects.create(
        source_resource=res_unchanged,
        started_at=t_30d,
        finished_at=t_30d,
        extraction_method="RENIPRESS_PNDA_DCAT_CSV_STREAM",
        resource_hash_sha256="b" * 64,
        run_status=IngestionRun.RunStatus.COMPLETED,
        validation_status=IngestionRun.ValidationStatus.PASSED,
    )
    IngestionRun.objects.create(
        source_resource=res_unchanged,
        started_at=now - timedelta(hours=2),
        finished_at=now - timedelta(hours=2),
        extraction_method="RENIPRESS_PNDA_DCAT_CSV_STREAM",
        resource_hash_sha256="b" * 64,
        run_status=IngestionRun.RunStatus.NO_CHANGES,
        validation_status=IngestionRun.ValidationStatus.PASSED,
    )
    r_unch = checker.evaluate_resource(res_unchanged, now=now)
    assert r_unch.status == FreshnessStatus.UNCHANGED_WITHIN_THRESHOLD
    assert r_unch.is_stale_alert is False
    assert r_unch.is_failure_alert is False

    # 4. Fuente fuera del umbral (>40 dias sin nuevo SHA-256, incluso con NO_CHANGES reciente) -> STALE
    res_stale = _make_resource("SRC-01", "renipress-stale")
    t_45d = now - timedelta(days=45)
    IngestionRun.objects.create(
        source_resource=res_stale,
        started_at=t_45d,
        finished_at=t_45d,
        extraction_method="RENIPRESS_PNDA_DCAT_CSV_STREAM",
        resource_hash_sha256="c" * 64,
        run_status=IngestionRun.RunStatus.COMPLETED,
        validation_status=IngestionRun.ValidationStatus.PASSED,
    )
    IngestionRun.objects.create(
        source_resource=res_stale,
        started_at=now - timedelta(hours=1),
        finished_at=now - timedelta(hours=1),
        extraction_method="RENIPRESS_PNDA_DCAT_CSV_STREAM",
        resource_hash_sha256="c" * 64,
        run_status=IngestionRun.RunStatus.NO_CHANGES,
        validation_status=IngestionRun.ValidationStatus.PASSED,
    )
    r_stale = checker.evaluate_resource(res_stale, now=now)
    assert r_stale.status == FreshnessStatus.STALE
    assert r_stale.is_stale_alert is True
    assert r_stale.is_failure_alert is False
    assert r_stale.days_since_last_content_change > 40.0

    # 5. Ultima ejecucion fallida -> LAST_RUN_FAILED (sin falsa alerta de obsolescencia)
    res_failed = _make_resource("SRC-04", "gobpe-failed")
    t_5d = now - timedelta(days=5)
    IngestionRun.objects.create(
        source_resource=res_failed,
        started_at=t_5d,
        finished_at=t_5d,
        extraction_method="GOB_PE_MINSA_HTML_METADATA_LINK",
        resource_hash_sha256="d" * 64,
        run_status=IngestionRun.RunStatus.COMPLETED,
        validation_status=IngestionRun.ValidationStatus.PASSED,
    )
    IngestionRun.objects.create(
        source_resource=res_failed,
        started_at=now - timedelta(minutes=30),
        finished_at=now - timedelta(minutes=30),
        extraction_method="GOB_PE_MINSA_HTML_METADATA_LINK",
        resource_hash_sha256="",
        run_status=IngestionRun.RunStatus.FAILED,
        validation_status=IngestionRun.ValidationStatus.FAILED,
        errors_count=1,
    )
    r_fail = checker.evaluate_resource(res_failed, now=now)
    assert r_fail.status == FreshnessStatus.LAST_RUN_FAILED
    assert r_fail.is_stale_alert is False
    assert r_fail.is_failure_alert is True

    # Auditoria registrable e inspeccionable
    assert AuditEvent.objects.filter(event_type="SOURCE_FRESHNESS_CHECKED").count() == 5


@pytest.mark.idempotency
@pytest.mark.django_db
def test_check_source_freshness_management_command_json_output_and_fail_on_alert():
    now = timezone.now()
    res = _make_resource("SRC-01", "renipress-cli-stale")
    old_ts = now - timedelta(days=42)
    IngestionRun.objects.create(
        source_resource=res,
        started_at=old_ts,
        finished_at=old_ts,
        extraction_method="RENIPRESS_PNDA_DCAT_CSV_STREAM",
        resource_hash_sha256="9" * 64,
        run_status=IngestionRun.RunStatus.COMPLETED,
        validation_status=IngestionRun.ValidationStatus.PASSED,
    )

    out = StringIO()
    call_command("check_source_freshness", source_code="SRC-01", stdout=out)
    parsed = json.loads(out.getvalue())
    assert parsed["total_resources"] == 1
    assert parsed["stale_alerts"] == 1
    assert parsed["failure_alerts"] == 0
    assert parsed["resources"][0]["status"] == "STALE"

    with pytest.raises(CommandError):
        call_command("check_source_freshness", source_code="SRC-01", fail_on_alert=True, stdout=StringIO())
