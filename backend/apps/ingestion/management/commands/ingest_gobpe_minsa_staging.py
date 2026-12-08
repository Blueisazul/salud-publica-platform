"""Comando Django controlado para ejecutar SRC-04 Gob.pe/MINSA en staging estricto.

Opera exclusivamente en modo METADATA_AND_LINK (Art. 9.b D.L. N.° 822):
- redistribution_allowed = False (Evidence.raw_payload_json permanece nulo).
- Nunca descarga ni almacena archivos PDF ni HTML completo.
- Nunca consulta parametros ?sheet= / &sheet= (prohibidos por robots.txt).
- Nunca publica documentos ni infiere vigencia (approval_status=PENDING).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone as dj_timezone

from apps.ingestion.connectors.gob_pe_minsa import (
    GOB_PE_INSTITUTION,
    GOB_PE_MINSA_NORMAS_URL,
    GOB_PE_SOURCE_CODE,
    GobPeMinsaConnector,
)
from apps.ingestion.pipeline import StagingIngestionPipeline
from apps.sources.models import Source, SourceResource


class Command(BaseCommand):
    help = "Ejecuta el conector SRC-04 Gob.pe/MINSA (metadatos y enlaces) hacia staging."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--offline-html",
            type=str,
            default="",
            help="Ruta local a un HTML sintetico/controlado para ejecucion offline.",
        )
        parser.add_argument(
            "--live",
            action="store_true",
            help="Habilita consulta HTTP controlada de primera pagina en www.gob.pe (requiere --confirm-live).",
        )
        parser.add_argument(
            "--confirm-live",
            action="store_true",
            help="Confirmacion explicita para consultar www.gob.pe respetando robots.txt y >=5 s.",
        )
        parser.add_argument("--start-date", type=str, default="", help="Filtro opcional YYYY-MM-DD.")
        parser.add_argument("--end-date", type=str, default="", help="Filtro opcional YYYY-MM-DD.")
        parser.add_argument("--norm-type", type=str, default="", help="ID de tipo en Gob.pe (ej. 20 = RM).")
        parser.add_argument("--artifact-dir", type=str, default="", help="Directorio local fuera de Git para sidecar.")
        parser.add_argument("--report-dir", type=str, default="", help="Directorio local fuera de Git para informe JSON.")
        parser.add_argument("--actor-id", type=str, default="cli-gobpe-minsa-staging")

    def handle(self, *args, **options) -> None:
        offline_html = options["offline_html"].strip()
        is_live = bool(options["live"])
        confirm_live = bool(options["confirm_live"])

        if bool(offline_html) == is_live:
            raise CommandError("Especifique exactamente uno de --offline-html <ruta> o --live --confirm-live.")
        if is_live and not confirm_live:
            raise CommandError("La consulta real a Gob.pe requiere confirmar expresamente con --confirm-live.")

        var_root = Path(settings.BACKEND_DIR) / "var"
        artifact_dir = Path(options["artifact_dir"]) if options["artifact_dir"] else var_root / "staging_artifacts"
        report_dir = Path(options["report_dir"]) if options["report_dir"] else var_root / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        source, _ = Source.objects.get_or_create(
            code=GOB_PE_SOURCE_CODE,
            defaults={
                "name": "Gob.pe — MINSA Normas y Documentos Legales (Metadatos y Enlaces)",
                "institution": GOB_PE_INSTITUTION,
                "license_type": Source.LicenseType.ART_9B_DL822,
                "redistribution_allowed": False,
                "terms_url": "https://www.gob.pe/robots.txt",
                "active": True,
            },
        )
        resource, _ = SourceResource.objects.get_or_create(
            source=source,
            resource_identifier="gobpe-minsa-normas-legales",
            defaults={
                "canonical_url": GOB_PE_MINSA_NORMAS_URL,
                "format": SourceResource.Format.HTML,
                "expected_frequency": "Weekly (date-windowed page 1, no sheet=)",
                "robots_policy_checked_at": dj_timezone.now(),
            },
        )

        pipeline = StagingIngestionPipeline()

        if is_live:
            with GobPeMinsaConnector.build_default_http_client() as client:
                connector = GobPeMinsaConnector(
                    http_client=client,
                    artifact_storage_dir=artifact_dir,
                    start_date=options["start_date"],
                    end_date=options["end_date"],
                    norm_type_id=options["norm_type"],
                )
                outcome = pipeline.execute(resource, connector, actor_id=options["actor_id"])
        else:
            html_path = Path(offline_html)
            if not html_path.exists():
                raise CommandError(f"Archivo HTML offline no encontrado: {html_path}")
            connector = GobPeMinsaConnector(
                offline_html_path=html_path,
                artifact_storage_dir=artifact_dir,
                start_date=options["start_date"],
                end_date=options["end_date"],
                norm_type_id=options["norm_type"],
            )
            outcome = pipeline.execute(resource, connector, actor_id=options["actor_id"])

        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        report_file = report_dir / f"gobpe_minsa_run_{outcome.run.pk}_{stamp}.json"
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
