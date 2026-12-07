"""Pipeline de ingesta offline/staging con trazabilidad, idempotencia y aislamiento.

Invariantes obligatorias (ADR-06 / ADR-09 / ADR-11):
1. Todo conector escribe unicamente en IngestionRun, Evidence, ValidationIssue y AuditEvent.
2. Ninguna ejecucion aprueba ni publica automaticamente en el catalogo ciudadano
   (`approval_status` siempre queda en `PENDING`).
3. Mismo SHA-256 o HTTP 304 -> `run_status = NO_CHANGES` sin duplicar Evidence.
4. Reprocesamiento idempotente desde Evidence conservada sin sobrescribir evidencia original.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from django.db import transaction
from django.utils import timezone

from apps.audit.models import AuditEvent
from apps.ingestion.connectors.base import (
    CollectedArtifact,
    ResourceMetadata,
    RunReport,
    SourceConnector,
    ValidationResult,
)
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource
from apps.validation.models import ValidationIssue


class UnverifiedSourceError(PermissionError):
    """Lanzado al intentar ingerir una fuente inactiva o sin licencia verificada (ADR-09)."""


@dataclass(frozen=True)
class PipelineExecutionOutcome:
    run: IngestionRun
    report: RunReport
    evidences_created: int
    issues_created: int


class StagingIngestionPipeline:
    """Orquesta conectores SourceConnector hacia la capa cruda/staging."""

    @staticmethod
    def _last_successful_run(source_resource: SourceResource) -> IngestionRun | None:
        return (
            IngestionRun.objects.filter(
                source_resource=source_resource,
                run_status__in=[
                    IngestionRun.RunStatus.COMPLETED,
                    IngestionRun.RunStatus.PARTIAL_ERROR,
                ],
            )
            .order_by("-started_at", "-id")
            .first()
        )

    @staticmethod
    def _latest_payload_hashes(source_resource: SourceResource) -> dict[str, str]:
        """Obtiene el ultimo payload_sha256 registrado por external_record_id."""
        latest: dict[str, str] = {}
        qs = (
            Evidence.objects.filter(ingestion_run__source_resource=source_resource)
            .order_by("captured_at", "id")
            .values_list("external_record_id", "payload_sha256")
        )
        for ext_id, payload_sha in qs.iterator(chunk_size=2000):
            latest[ext_id] = payload_sha
        return latest

    @transaction.atomic
    def execute(
        self,
        source_resource: SourceResource,
        connector: SourceConnector,
        *,
        actor_id: str = "staging-pipeline",
    ) -> PipelineExecutionOutcome:
        source = source_resource.source
        if not source.active or source.license_type == Source.LicenseType.NO_VERIFICADA:
            raise UnverifiedSourceError(
                f"Fuente {source.code} bloqueada: active={source.active}, "
                f"license_type={source.license_type}. Solo se permiten fuentes activas con licencia verificada."
            )

        previous_run = self._last_successful_run(source_resource)
        try:
            metadata = connector.fetch_metadata()
        except Exception as exc:
            now = timezone.now()
            run = IngestionRun.objects.create(
                source_resource=source_resource,
                extraction_method="METADATA_FETCH_FAILED",
                run_status=IngestionRun.RunStatus.FAILED,
                validation_status=IngestionRun.ValidationStatus.FAILED,
                errors_count=1,
                approval_status=IngestionRun.ApprovalStatus.PENDING,
                finished_at=now,
                report_json={"fatal_error": str(exc)},
            )
            ValidationIssue.objects.create(
                ingestion_run=run,
                entity_type="SourceResource",
                entity_id=source_resource.resource_identifier,
                issue_code="COLLECTION_ERROR",
                severity=ValidationIssue.Severity.CRITICA,
                description=f"Fallo al verificar metadatos de la fuente: {exc}",
            )
            AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                actor_id=actor_id,
                entity_type="IngestionRun",
                entity_id=str(run.pk),
                event_type="INGESTION_FAILED",
                diff_after_json={"run_status": run.run_status, "error": str(exc)},
                ingestion_run=run,
            )
            report = RunReport(
                source_code=source.code,
                resource_identifier=source_resource.resource_identifier,
                canonical_url=source_resource.canonical_url,
                extraction_method="METADATA_FETCH_FAILED",
                captured_at=now,
                resource_hash_sha256="",
                http_etag="",
                http_last_modified="",
                not_modified=False,
                records_seen=0,
                valid_records_count=0,
                errors_count=1,
                warnings_count=0,
                validation_status=IngestionRun.ValidationStatus.FAILED,
                approval_status=IngestionRun.ApprovalStatus.PENDING,
                fatal_error=str(exc),
            )
            return PipelineExecutionOutcome(run=run, report=report, evidences_created=0, issues_created=1)

        run = IngestionRun.objects.create(
            source_resource=source_resource,
            extraction_method=metadata.extraction_method,
            source_published_at=metadata.source_published_at,
            run_status=IngestionRun.RunStatus.RUNNING,
            approval_status=IngestionRun.ApprovalStatus.PENDING,
        )

        try:
            artifact = connector.download_or_collect(
                metadata,
                previous_etag=previous_run.http_etag if previous_run else "",
                previous_last_modified=previous_run.http_last_modified if previous_run else "",
            )
        except Exception as exc:
            run.finished_at = timezone.now()
            run.run_status = IngestionRun.RunStatus.FAILED
            run.validation_status = IngestionRun.ValidationStatus.FAILED
            run.errors_count = 1
            run.approval_status = IngestionRun.ApprovalStatus.PENDING
            run.report_json = {"fatal_error": str(exc)}
            run.save()

            ValidationIssue.objects.create(
                ingestion_run=run,
                entity_type="SourceResource",
                entity_id=source_resource.resource_identifier,
                issue_code="COLLECTION_ERROR",
                severity=ValidationIssue.Severity.CRITICA,
                description=f"Fallo en recoleccion: {exc}",
            )
            AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                actor_id=actor_id,
                entity_type="IngestionRun",
                entity_id=str(run.pk),
                event_type="INGESTION_FAILED",
                diff_after_json={"run_status": run.run_status, "error": str(exc)},
                ingestion_run=run,
            )
            report = RunReport(
                source_code=metadata.source_code,
                resource_identifier=metadata.resource_identifier,
                canonical_url=metadata.canonical_url,
                extraction_method=metadata.extraction_method,
                captured_at=metadata.captured_at,
                resource_hash_sha256="",
                http_etag="",
                http_last_modified="",
                not_modified=False,
                records_seen=0,
                valid_records_count=0,
                errors_count=1,
                warnings_count=0,
                validation_status=IngestionRun.ValidationStatus.FAILED,
                approval_status=IngestionRun.ApprovalStatus.PENDING,
                fatal_error=str(exc),
            )
            return PipelineExecutionOutcome(run=run, report=report, evidences_created=0, issues_created=1)

        # Comprobacion de idempotencia: HTTP 304 o mismo SHA-256 del ultimo lote exitoso
        unchanged_by_sha = (
            previous_run is not None
            and bool(artifact.sha256)
            and previous_run.resource_hash_sha256 == artifact.sha256
        )
        if artifact.not_modified or unchanged_by_sha:
            effective_sha = artifact.sha256 or (previous_run.resource_hash_sha256 if previous_run else "")
            unchanged_artifact = CollectedArtifact(
                metadata=artifact.metadata,
                raw_bytes=b"",
                sha256=effective_sha,
                not_modified=True,
                http_status=artifact.http_status,
                content_type=artifact.content_type,
            )
            empty_validation = ValidationResult()
            report = connector.emit_run_report(unchanged_artifact, empty_validation)

            run.finished_at = timezone.now()
            run.resource_hash_sha256 = effective_sha
            run.http_etag = artifact.metadata.http_etag or (previous_run.http_etag if previous_run else "")
            run.http_last_modified = artifact.metadata.http_last_modified or (
                previous_run.http_last_modified if previous_run else ""
            )
            run.run_status = IngestionRun.RunStatus.NO_CHANGES
            run.validation_status = IngestionRun.ValidationStatus.PASSED
            run.approval_status = IngestionRun.ApprovalStatus.PENDING
            run.report_json = report.to_dict()
            run.save()

            AuditEvent.objects.create(
                actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
                actor_id=actor_id,
                entity_type="IngestionRun",
                entity_id=str(run.pk),
                event_type="INGESTION_NO_CHANGES",
                diff_after_json={
                    "resource_hash_sha256": effective_sha,
                    "not_modified_http": artifact.not_modified,
                    "unchanged_by_sha": unchanged_by_sha,
                },
                ingestion_run=run,
            )
            return PipelineExecutionOutcome(run=run, report=report, evidences_created=0, issues_created=0)

        raw_rows, parse_issues, fatal_error = connector.parse_to_staging(artifact)
        validation = connector.validate(artifact, raw_rows, parse_issues, fatal_error)
        report = connector.emit_run_report(artifact, validation)

        prior_hashes = self._latest_payload_hashes(source_resource)
        allow_raw = source_resource.source.redistribution_allowed
        license_note = source_resource.source.get_license_type_display()

        evidences_created = 0
        records_changed = 0
        duplicate_errors = 0
        seen_external_ids: set[str] = set()
        issues_created = 0
        evidence_batch: list[Evidence] = []
        issue_batch: list[ValidationIssue] = []

        for rec in validation.valid_records:
            if rec.external_record_id in seen_external_ids:
                duplicate_errors += 1
                issue_batch.append(
                    ValidationIssue(
                        ingestion_run=run,
                        entity_type=rec.entity_type,
                        entity_id=rec.external_record_id,
                        issue_code="DUPLICATE_EXTERNAL_RECORD_ID",
                        severity=ValidationIssue.Severity.ALTA,
                        description=(
                            f"Identificador externo duplicado dentro del mismo lote: "
                            f"{rec.external_record_id}."
                        ),
                    )
                )
                issues_created += 1
                continue

            seen_external_ids.add(rec.external_record_id)
            prev_hash = prior_hashes.get(rec.external_record_id)
            if prev_hash != rec.payload_sha256:
                records_changed += 1
            evidence_batch.append(
                Evidence(
                    ingestion_run=run,
                    external_record_id=rec.external_record_id,
                    source_url=rec.source_url,
                    payload_sha256=rec.payload_sha256,
                    raw_payload_json=rec.raw_payload if allow_raw else None,
                    license_note=license_note,
                )
            )
            evidences_created += 1

        if evidence_batch:
            Evidence.objects.bulk_create(evidence_batch, batch_size=2000)

        for issue in validation.issues:
            issue_batch.append(
                ValidationIssue(
                    ingestion_run=run,
                    entity_type=issue.entity_type,
                    entity_id=issue.entity_id,
                    issue_code=issue.issue_code,
                    severity=issue.severity,
                    description=issue.description,
                )
            )
            issues_created += 1

        if issue_batch:
            ValidationIssue.objects.bulk_create(issue_batch, batch_size=2000)

        total_errors = validation.errors_count + duplicate_errors
        if validation.fatal_file_error or (total_errors > 0 and evidences_created == 0):
            final_status = IngestionRun.RunStatus.FAILED
            effective_validation_status = IngestionRun.ValidationStatus.FAILED
        elif total_errors > 0:
            final_status = IngestionRun.RunStatus.PARTIAL_ERROR
            effective_validation_status = IngestionRun.ValidationStatus.PASSED_WITH_WARNINGS
        else:
            final_status = IngestionRun.RunStatus.COMPLETED
            effective_validation_status = validation.validation_status

        run.finished_at = timezone.now()
        run.resource_hash_sha256 = artifact.sha256
        run.http_etag = artifact.metadata.http_etag
        run.http_last_modified = artifact.metadata.http_last_modified
        run.run_status = final_status
        run.records_seen = validation.records_seen
        run.records_changed = records_changed
        run.errors_count = total_errors
        run.warnings_count = validation.warnings_count
        run.validation_status = effective_validation_status
        run.approval_status = IngestionRun.ApprovalStatus.PENDING
        run.report_json = report.to_dict()
        run.save()

        AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
            actor_id=actor_id,
            entity_type="IngestionRun",
            entity_id=str(run.pk),
            event_type="INGESTION_STAGED",
            diff_after_json={
                "run_status": run.run_status,
                "validation_status": run.validation_status,
                "approval_status": run.approval_status,
                "resource_hash_sha256": run.resource_hash_sha256,
                "records_seen": run.records_seen,
                "records_changed": run.records_changed,
                "evidences_created": evidences_created,
                "issues_created": issues_created,
            },
            ingestion_run=run,
        )

        return PipelineExecutionOutcome(
            run=run,
            report=report,
            evidences_created=evidences_created,
            issues_created=issues_created,
        )

    @transaction.atomic
    def reprocess_from_evidence(
        self,
        original_run: IngestionRun,
        connector: SourceConnector,
        *,
        actor_id: str = "staging-reprocessor",
    ) -> ValidationResult:
        """Reprocesa de forma idempotente desde Evidence conservada sin duplicar registros."""
        evidences = list(original_run.evidences.order_by("id"))
        raw_rows = [ev.raw_payload_json for ev in evidences if ev.raw_payload_json is not None]
        metadata = ResourceMetadata(
            source_code=original_run.source_resource.source.code,
            resource_identifier=original_run.source_resource.resource_identifier,
            canonical_url=original_run.source_resource.canonical_url,
            extraction_method=f"REPROCESS:{original_run.extraction_method}",
        )
        synthetic_bytes = json.dumps(raw_rows, sort_keys=True, ensure_ascii=False).encode("utf-8")
        artifact = CollectedArtifact(
            metadata=metadata,
            raw_bytes=synthetic_bytes,
            sha256=original_run.resource_hash_sha256,
            not_modified=False,
        )
        validation = connector.validate(artifact, raw_rows, [], None)

        AuditEvent.objects.create(
            actor_type=AuditEvent.ActorType.SYSTEM_INGESTION,
            actor_id=actor_id,
            entity_type="IngestionRun",
            entity_id=str(original_run.pk),
            event_type="INGESTION_REPROCESSED",
            diff_after_json={
                "records_seen": validation.records_seen,
                "valid_records": len(validation.valid_records),
                "errors_count": validation.errors_count,
                "warnings_count": validation.warnings_count,
                "evidences_mutated": 0,
            },
            ingestion_run=original_run,
        )
        return validation
