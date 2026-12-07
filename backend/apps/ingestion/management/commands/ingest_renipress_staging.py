"""Comando Django controlado para ejecutar SRC-01 RENIPRESS en modo staging estricto.

Nunca publica registros en el catalogo ciudadano (approval_status=PENDING).
Los artefactos crudos e informes se almacenan bajo backend/var/ (excluido de Git).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone as dj_timezone

from apps.ingestion.connectors.renipress import (
    RENIPRESS_DATASET_URL,
    RENIPRESS_DCAT_XML_URL,
    RENIPRESS_SOURCE_CODE,
    RenipressPndaConnector,
)
from apps.ingestion.pipeline import StagingIngestionPipeline
from apps.sources.models import Source, SourceResource


class Command(BaseCommand):
    help = "Ejecuta el conector SRC-01 RENIPRESS hacia staging (sin autopublicacion)."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--offline-csv",
            type=str,
            default="",
            help="Ruta local a un archivo CSV RENIPRESS para ejecucion offline controlada.",
        )
        parser.add_argument(
            "--live",
            action="store_true",
            help="Habilita adquisicion HTTP controlada desde PNDA oficial (requiere --confirm-live).",
        )
        parser.add_argument(
            "--confirm-live",
            action="store_true",
            help="Confirmacion explicita para realizar solicitudes HTTP reales contra PNDA.",
        )
        parser.add_argument(
            "--artifact-dir",
            type=str,
            default="",
            help="Directorio local controlado fuera de Git para conservar evidencias crudas.",
        )
        parser.add_argument(
            "--report-dir",
            type=str,
            default="",
            help="Directorio local fuera de Git para escribir el informe JSON reproducible.",
        )
        parser.add_argument(
            "--actor-id",
            type=str,
            default="cli-renipress-staging",
            help="Identificador de actor registrado en AuditEvent.",
        )

    def handle(self, *args, **options) -> None:
        offline_csv = options["offline_csv"].strip()
        is_live = bool(options["live"])
        confirm_live = bool(options["confirm_live"])

        if bool(offline_csv) == is_live:
            raise CommandError("Especifique exactamente uno de --offline-csv <ruta> o --live --confirm-live.")
        if is_live and not confirm_live:
            raise CommandError("La adquisicion real requiere confirmar expresamente con --confirm-live.")

        var_root = Path(settings.BACKEND_DIR) / "var"
        artifact_dir = Path(options["artifact_dir"]) if options["artifact_dir"] else var_root / "staging_artifacts"
        report_dir = Path(options["report_dir"]) if options["report_dir"] else var_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        source, _ = Source.objects.get_or_create(
            code=RENIPRESS_SOURCE_CODE,
            defaults={
                "name": "RENIPRESS — Registro Nacional de IPRESS (Ficha activa PNDA)",
                "institution": "Superintendencia Nacional de Salud (SUSALUD)",
                "license_type": Source.LicenseType.ODC_BY,
                "redistribution_allowed": True,
                "terms_url": RENIPRESS_DATASET_URL,
                "active": True,
            },
        )
        resource, _ = SourceResource.objects.get_or_create(
            source=source,
            resource_identifier="renipress-pnda-csv",
            defaults={
                "canonical_url": RENIPRESS_DCAT_XML_URL,
                "format": SourceResource.Format.CSV,
                "expected_frequency": "Monthly (R/P1M)",
                "robots_policy_checked_at": dj_timezone.now(),
            },
        )

        pipeline = StagingIngestionPipeline()

        if is_live:
            with RenipressPndaConnector.build_default_http_client() as client:
                connector = RenipressPndaConnector(
                    http_client=client,
                    artifact_storage_dir=artifact_dir,
                    verify_license_page=True,
                )
                outcome = pipeline.execute(resource, connector, actor_id=options["actor_id"])
        else:
            csv_path = Path(offline_csv)
            if not csv_path.exists():
                raise CommandError(f"Archivo CSV offline no encontrado: {csv_path}")
            connector = RenipressPndaConnector(
                offline_csv_path=csv_path,
                artifact_storage_dir=artifact_dir,
                verify_license_page=False,
            )
            outcome = pipeline.execute(resource, connector, actor_id=options["actor_id"])

        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        report_file = report_dir / f"renipress_run_{outcome.run.pk}_{stamp}.json"
        payload = {
            "ingestion_run_id": outcome.run.pk,
            "run_status": outcome.run.run_status,
            "validation_status": outcome.run.validation_status,
            "approval_status": outcome.run.approval_status,
            "evidences_created": outcome.evidences_created,
            "issues_created": outcome.issues_created,
            "records_seen": outcome.run.records_seen,
            "records_changed": outcome.run.records_changed,
            "errors_count": outcome.run.errors_count,
            "warnings_count": outcome.run.warnings_count,
            "resource_hash_sha256": outcome.run.resource_hash_sha256,
            "http_etag": outcome.run.http_etag,
            "http_last_modified": outcome.run.http_last_modified,
            "report": outcome.report.to_dict(),
        }
        report_file.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        self.stdout.write(json.dumps({"report_file": str(report_file), **payload}, indent=2, ensure_ascii=False))
