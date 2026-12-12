"""Comando CLI reproducible para auditar e importar limites distritales IGN (F4-03)."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from apps.establishments.ign_shapefile import read_ign_shapefile_zip
from apps.establishments.territorial import (
    IGN_DEFAULT_LICENSE,
    IGN_DEFAULT_SOURCE_NAME,
    IGN_DEFAULT_SOURCE_URL,
    IgnTerritorialImportService,
)


class Command(BaseCommand):
    help = (
        "Audita y/o importa limites distritales oficiales IGN (DISTRITOS_LIMITES.zip) "
        "hacia AdministrativeArea en PostgreSQL + PostGIS reales de forma idempotente."
    )

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--zip-path",
            required=True,
            help="Ruta local al archivo DISTRITOS_LIMITES.zip (fuera de Git).",
        )
        parser.add_argument(
            "--audit-only",
            action="store_true",
            help="Ejecuta unicamente la auditoria estructural/CRS/UBIGEO del ZIP sin tocar BD.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Evalua la importacion contra PostGIS sin persistir cambios.",
        )
        parser.add_argument("--source-name", default=IGN_DEFAULT_SOURCE_NAME)
        parser.add_argument("--source-url", default=IGN_DEFAULT_SOURCE_URL)
        parser.add_argument("--license", dest="license_name", default=IGN_DEFAULT_LICENSE)
        parser.add_argument(
            "--version-date",
            default="",
            help="Fecha de version YYYY-MM-DD (por defecto toma la fecha del .dbf).",
        )
        parser.add_argument("--actor-id", default="cli:import_ign_territorial_limits")

    def handle(self, *args, **options) -> None:
        zip_path = Path(options["zip_path"])
        if not zip_path.exists():
            raise CommandError(f"Archivo ZIP no encontrado: {zip_path}")

        if options["audit_only"]:
            summary, _features = read_ign_shapefile_zip(zip_path)
            self.stdout.write(json.dumps(asdict(summary), indent=2, ensure_ascii=False))
            return

        version_date = (
            date.fromisoformat(options["version_date"]) if options["version_date"] else None
        )
        service = IgnTerritorialImportService()
        report = service.import_from_zip(
            zip_path,
            source_name=options["source_name"],
            source_url=options["source_url"],
            license_name=options["license_name"],
            version_date=version_date,
            actor_id=options["actor_id"],
            dry_run=bool(options["dry_run"]),
        )
        payload = asdict(report)
        payload["outcomes_sample"] = payload.pop("outcomes")[:20]
        self.stdout.write(json.dumps(payload, indent=2, ensure_ascii=False))
