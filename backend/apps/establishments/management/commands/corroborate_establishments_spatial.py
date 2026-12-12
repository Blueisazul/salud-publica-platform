"""Comando CLI reproducible para corroboracion espacial PostGIS de ubicaciones (F4-03)."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import asdict

from django.core.management.base import BaseCommand

from apps.establishments.models import GeographicLocation
from apps.establishments.territorial import PostgisSpatialCorroborationService


class Command(BaseCommand):
    help = (
        "Ejecuta corroboracion espacial punto-en-poligono (ST_Contains / ST_Covers) "
        "sobre ubicaciones vigentes usando limites IGN cargados en PostgreSQL + PostGIS."
    )

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--cod-ipress",
            default="",
            help="Filtrar por uno o varios COD_IPRESS separados por coma.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Evalua sin persistir cambios en GeographicLocation ni ValidationIssue.",
        )
        parser.add_argument("--actor-id", default="cli:corroborate_establishments_spatial")

    def handle(self, *args, **options) -> None:
        qs = GeographicLocation.objects.filter(is_current=True).select_related(
            "establishment", "evidence", "evidence__ingestion_run"
        )
        if options["cod_ipress"]:
            codes = [c.strip() for c in options["cod_ipress"].split(",") if c.strip()]
            qs = qs.filter(establishment__cod_ipress__in=codes)

        service = PostgisSpatialCorroborationService()
        outcomes = []
        counts: Counter[str] = Counter()
        for loc in qs.order_by("id"):
            out = service.corroborate_location(
                loc,
                actor_id=options["actor_id"],
                dry_run=bool(options["dry_run"]),
            )
            counts[out.result] += 1
            outcomes.append(asdict(out))

        self.stdout.write(
            json.dumps(
                {
                    "total_evaluated": len(outcomes),
                    "counts_by_result": dict(counts),
                    "dry_run": bool(options["dry_run"]),
                    "outcomes": outcomes[:50],
                },
                indent=2,
                ensure_ascii=False,
            )
        )
