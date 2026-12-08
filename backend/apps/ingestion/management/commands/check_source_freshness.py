"""Comando Django para comprobar frescura de fuentes activas (ADR-09 / DEC-14).

Pensado para ejecucion manual o programada (Cron / Task Scheduler / GitHub Actions)
sin introducir servicios externos ni colas.
"""

from __future__ import annotations

import json

from django.core.management.base import BaseCommand, CommandError

from apps.ingestion.freshness import (
    DEFAULT_GENERIC_MAX_STALE_DAYS,
    DEFAULT_RENIPRESS_MAX_STALE_DAYS,
    SourceFreshnessChecker,
)


class Command(BaseCommand):
    help = "Evalua frescura de fuentes activas conforme a ADR-09 (DEC-14)."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--source-code",
            type=str,
            default="",
            help="Filtrar por codigo de fuente (ej. SRC-01 o SRC-04).",
        )
        parser.add_argument(
            "--renipress-max-days",
            type=int,
            default=DEFAULT_RENIPRESS_MAX_STALE_DAYS,
            help="Umbral maximo de dias sin nuevo SHA-256 para SRC-01 (por defecto 40).",
        )
        parser.add_argument(
            "--default-max-days",
            type=int,
            default=DEFAULT_GENERIC_MAX_STALE_DAYS,
            help="Umbral maximo por defecto en dias para otras fuentes (por defecto 14).",
        )
        parser.add_argument(
            "--no-audit",
            action="store_true",
            help="Evaluar sin registrar AuditEvent SOURCE_FRESHNESS_CHECKED.",
        )
        parser.add_argument(
            "--fail-on-alert",
            action="store_true",
            help="Finalizar con error si existe alguna alerta de frescura o fallo de ejecucion.",
        )
        parser.add_argument(
            "--actor-id",
            type=str,
            default="cli-freshness-check",
            help="Identificador de actor registrado en AuditEvent.",
        )

    def handle(self, *args, **options) -> None:
        checker = SourceFreshnessChecker(
            renipress_max_stale_days=options["renipress_max_days"],
            default_max_stale_days=options["default_max_days"],
        )
        reports = checker.evaluate_all_active(
            source_code=options["source_code"],
            record_audit=not bool(options["no_audit"]),
            actor_id=options["actor_id"],
        )
        payload = {
            "total_resources": len(reports),
            "stale_alerts": sum(1 for r in reports if r.is_stale_alert),
            "failure_alerts": sum(1 for r in reports if r.is_failure_alert),
            "resources": [r.to_dict() for r in reports],
        }
        self.stdout.write(json.dumps(payload, indent=2, ensure_ascii=False))
        if options["fail_on_alert"] and (payload["stale_alerts"] > 0 or payload["failure_alerts"] > 0):
            raise CommandError(
                f"Alertas activas de frescura/ejecucion detectadas "
                f"(stale={payload['stale_alerts']}, failure={payload['failure_alerts']})."
            )
