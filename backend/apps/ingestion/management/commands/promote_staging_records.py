"""Comando Django controlado para promover registros de staging a Capa 2.

Exige identificadores explicitos de Evidence y una Review humana previa (APROBAR).
Nunca aprueba ni publica registros en el catalogo ciudadano.
"""

from __future__ import annotations

import json

from django.core.management.base import BaseCommand, CommandError

from apps.ingestion.promotion import (
    PromotionAuthorizationError,
    PromotionEligibilityError,
    StagingPromotionService,
)
from apps.validation.models import Review


class Command(BaseCommand):
    help = "Promueve registros de staging (Evidence) explicitamente identificados hacia Capa 2."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--evidence-ids",
            type=str,
            required=True,
            help="Lista separada por comas de IDs numericos de Evidence a promover.",
        )
        parser.add_argument(
            "--review-id",
            type=int,
            required=True,
            help="ID de la Review humana (action=APROBAR con reviewer_user) que autoriza la promocion.",
        )
        parser.add_argument(
            "--actor-id",
            type=str,
            default="cli-staging-promotion",
            help="Identificador del proceso o usuario solicitante para AuditEvent.",
        )

    def handle(self, *args, **options) -> None:
        raw_ids = [chunk.strip() for chunk in options["evidence_ids"].split(",") if chunk.strip()]
        try:
            evidence_ids = [int(item) for item in raw_ids]
        except ValueError as exc:
            raise CommandError(f"--evidence-ids debe contener enteros separados por coma: {exc}") from exc

        review = Review.objects.select_related("reviewer_user").filter(pk=options["review_id"]).first()
        if review is None:
            raise CommandError(f"Review#{options['review_id']} no encontrada.")

        service = StagingPromotionService()
        try:
            outcome = service.promote_evidences(
                evidence_ids=evidence_ids,
                review=review,
                requested_by=options["actor_id"],
            )
        except (PromotionAuthorizationError, PromotionEligibilityError) as exc:
            raise CommandError(str(exc)) from exc

        self.stdout.write(json.dumps(outcome.to_dict(), indent=2, ensure_ascii=False))
