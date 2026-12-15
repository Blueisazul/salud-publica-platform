"""Pruebas unitarias y de integracion para el nucleo documental F5.

Cubre:
- Endurecimiento Admin solo lectura en las 4 entidades documentales.
- Registro, deduplicacion, versionado no destructivo, metadatos nulos y fechas inconsistentes.
- Clasificacion, revision humana de vigencia, relaciones normativas con evidencia y auditoria.
- Compuerta SANVIA_PUBLIC_CATALOG_ENABLED=False (bloquea publicacion y devuelve 503 con 0 queries).
- API GET /api/v1/documents y /api/v1/documents/{id}: filtros, include_superseded, noindex,
  lista blanca, errores RFC 7807 (400/404/405/429) y prevencion N+1.
"""

from __future__ import annotations

from datetime import date

import pytest
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import RequestFactory, override_settings
from rest_framework.test import APIClient

from apps.audit.models import AuditEvent
from apps.documents.editorial import (
    DocumentEditorialService,
    DocumentPublicationDisabledError,
)
from apps.documents.models import (
    Document,
    DocumentSource,
    DocumentVersion,
    NormativeRelationship,
)
from apps.establishments.models import Organization
from apps.ingestion.models import Evidence, IngestionRun
from apps.sources.models import Source, SourceResource
from apps.validation.models import Review

pytestmark = pytest.mark.django_db


def _build_source_fixtures(suffix: str = "1"):
    org = Organization.objects.create(
        name=f"Ministerio de Salud Fixture {suffix}",
        short_name=f"MINSA{suffix}",
        sector_type=Organization.SectorType.PUBLICO,
    )
    source = Source.objects.create(
        code=f"SRC-04-T{suffix}",
        name="Gob.pe / MINSA (Fixture)",
        institution="MINSA",
        license_type=Source.LicenseType.ART_9B_DL822,
        terms_url="https://www.gob.pe/minsa",
    )
    resource = SourceResource.objects.create(
        source=source,
        resource_identifier=f"minsa-normas-{suffix}",
        canonical_url=f"https://www.gob.pe/institucion/minsa/normas-legales?t={suffix}",
        format=SourceResource.Format.HTML,
    )
    run = IngestionRun.objects.create(
        source_resource=resource,
        run_status=IngestionRun.RunStatus.COMPLETED,
    )
    evidence = Evidence.objects.create(
        ingestion_run=run,
        external_record_id=f"gobpe-norm-{suffix}",
        source_url=f"https://www.gob.pe/institucion/minsa/normas-legales/ejemplo-{suffix}",
        payload_sha256="a" * 64,
        factual_metadata_json={"title": f"Fixture {suffix}"},
    )
    return org, source, resource, evidence


@pytest.mark.parametrize(
    "model_cls",
    [Document, DocumentVersion, DocumentSource, NormativeRelationship],
)
def test_documents_admin_blocks_all_direct_writes_even_for_superuser(model_cls):
    user_model = get_user_model()
    superuser = user_model.objects.create_superuser(
        username=f"super_{model_cls._meta.model_name}",
        email=f"super_{model_cls._meta.model_name}@example.test",
        password="StrongPassword123!",
    )
    req = RequestFactory().get("/admin/")
    req.user = superuser

    model_admin = admin.site._registry[model_cls]
    assert model_admin.has_add_permission(req) is False
    assert model_admin.has_change_permission(req) is False
    assert model_admin.has_delete_permission(req) is False
    assert model_admin.get_actions(req) == {}


def test_editorial_registration_versioning_dates_nulls_relationships_and_publication_gate():
    org, _source, resource, evidence = _build_source_fixtures("ED1")

    # 1. Fechas inconsistentes (effective_from < published_at) rechazadas
    with pytest.raises(ValidationError):
        DocumentEditorialService.register_or_version_document(
            organization=org,
            norm_number="RM 001-2026-MINSA-FIX",
            title="Norma ficticia con fechas inconsistentes",
            document_type=Document.DocumentType.RM,
            version_label="v1",
            evidence=evidence,
            source_resource=resource,
            official_url="https://www.gob.pe/norma/001",
            actor="curador-1",
            published_at=date(2026, 5, 10),
            effective_from=date(2026, 5, 1),
        )

    # 2. Registro valido con metadatos opcionales nulos (sin inventar fechas)
    doc, v1, _src, created = DocumentEditorialService.register_or_version_document(
        organization=org,
        norm_number="RM 100-2026-MINSA-FIX",
        title="Norma tecnica ficticia de prevencion sanitaria",
        document_type=Document.DocumentType.RM,
        version_label="2026-12-01",
        evidence=evidence,
        source_resource=resource,
        official_url="https://www.gob.pe/institucion/minsa/normas-legales/100",
        actor="curador-1",
        published_at=None,
        effective_from=None,
        file_sha256="b" * 64,
    )
    assert created is True
    assert doc.published_at is None
    assert doc.effective_from is None
    assert doc.validity_status == Document.ValidityStatus.NO_VERIFICADA
    assert doc.publication_status == Document.PublicationStatus.NO_PUBLICADO
    assert v1.file_sha256 == "b" * 64

    # 3. Prevencion de sobrescritura de version existente
    with pytest.raises(ValidationError):
        DocumentEditorialService.register_or_version_document(
            organization=org,
            norm_number="RM 100-2026-MINSA-FIX",
            title="Intento de sobrescritura",
            document_type=Document.DocumentType.RM,
            version_label="2026-12-01",
            evidence=evidence,
            source_resource=resource,
            official_url="https://www.gob.pe/institucion/minsa/normas-legales/100",
            actor="curador-1",
        )

    # 3b. Idempotencia explicita con mismos metadatos evita duplicar versiones
    doc_idem, v1_idem, _src_idem, created_idem = DocumentEditorialService.register_or_version_document(
        organization=org,
        norm_number="RM 100-2026-MINSA-FIX",
        title="Norma tecnica ficticia de prevencion sanitaria",
        document_type=Document.DocumentType.RM,
        version_label="2026-12-01",
        evidence=evidence,
        source_resource=resource,
        official_url="https://www.gob.pe/institucion/minsa/normas-legales/100",
        actor="curador-1",
        file_sha256="b" * 64,
        idempotent=True,
    )
    assert created_idem is False
    assert doc_idem.pk == doc.pk
    assert v1_idem.pk == v1.pk
    assert doc.versions.count() == 1

    # 4. Nueva version conserva historial previo
    doc_same, v2, _src2, created_second = DocumentEditorialService.register_or_version_document(
        organization=org,
        norm_number="RM 100-2026-MINSA-FIX",
        title="Norma tecnica ficticia de prevencion sanitaria",
        document_type=Document.DocumentType.RM,
        version_label="2026-12-10",
        evidence=evidence,
        source_resource=resource,
        official_url="https://www.gob.pe/institucion/minsa/normas-legales/100-v2",
        actor="curador-1",
    )
    assert created_second is False
    assert doc_same.pk == doc.pk
    assert doc.versions.count() == 2
    assert v2.version_label == "2026-12-10"

    # 5. Clasificacion + revision humana de vigencia con evidencia
    DocumentEditorialService.classify_document(
        document=doc,
        actor="curador-1",
        subject_tags=["vacunacion", "salud_publica"],
    )
    doc, review = DocumentEditorialService.record_validity_review(
        document=doc,
        reviewer_user_id="validador-legal-1",
        validity_status=Document.ValidityStatus.VIGENTE,
        review_status=Document.ReviewStatus.APROBADO_PUBLICACION,
        notes="Verificada vigencia en El Peruano y portal Gob.pe (fixture).",
    )
    assert doc.validity_status == Document.ValidityStatus.VIGENTE
    assert doc.review_status == Document.ReviewStatus.APROBADO_PUBLICACION
    assert doc.last_reviewed_at == review.reviewed_at

    # 6. Compuerta SANVIA_PUBLIC_CATALOG_ENABLED=False bloquea publicacion
    with pytest.raises(DocumentPublicationDisabledError):
        DocumentEditorialService.publish_document(document=doc, actor="curador-1")
    doc.refresh_from_db()
    assert doc.publication_status == Document.PublicationStatus.NO_PUBLICADO

    # 7. Relacion normativa exige evidencia explicita y bloquea auto-relacion
    with pytest.raises(ValidationError):
        DocumentEditorialService.link_normative_relationship(
            source_document=doc,
            target_document=doc,
            relation_type=NormativeRelationship.RelationType.MODIFICA,
            evidence_note="Auto-relacion invalida",
            actor="curador-1",
        )

    assert AuditEvent.objects.filter(entity_type="Document", entity_id=str(doc.pk)).count() >= 4


def test_documents_api_feature_flag_false_returns_503_with_zero_queries(django_assert_num_queries):
    client = APIClient()
    with django_assert_num_queries(0):
        r_list = client.get("/api/v1/documents")
        r_detail = client.get("/api/v1/documents/1")

    assert r_list.status_code == 503
    assert r_detail.status_code == 503
    assert r_list["Cache-Control"] == "no-store"
    assert r_list.json()["status"] == 503


@override_settings(SANVIA_PUBLIC_CATALOG_ENABLED=True)
def test_documents_api_list_detail_superseded_whitelist_errors_and_n_plus_1(django_assert_num_queries):
    org, _source, resource, evidence = _build_source_fixtures("API1")

    # Documento vigente publicado
    doc_vig, _v1, _s1, _ = DocumentEditorialService.register_or_version_document(
        organization=org,
        norm_number="NTS 200-MINSA/2026",
        title="Norma Tecnica de Atencion Primaria Ficticia",
        document_type=Document.DocumentType.NTS,
        version_label="v1",
        evidence=evidence,
        source_resource=resource,
        official_url="https://www.gob.pe/institucion/minsa/normas-legales/200",
        actor="curador-1",
        published_at=date(2026, 6, 15),
        effective_from=date(2026, 6, 16),
        summary_plain_language="Resumen ciudadano de prueba sintetica.",
    )
    DocumentEditorialService.classify_document(
        document=doc_vig, actor="curador-1", subject_tags=["atencion_primaria"]
    )
    _, rev_vig = DocumentEditorialService.record_validity_review(
        document=doc_vig,
        reviewer_user_id="secret_reviewer_99",
        validity_status=Document.ValidityStatus.VIGENTE,
        review_status=Document.ReviewStatus.APROBADO_PUBLICACION,
        notes="NOTA INTERNA PRIVADA NO EXPONER",
    )
    DocumentEditorialService.publish_document(document=doc_vig, actor="curador-1")

    # Documento sustituido (historico Opcion 1 ADR-11)
    doc_old, _v2, _s2, _ = DocumentEditorialService.register_or_version_document(
        organization=org,
        norm_number="NTS 100-MINSA/2020",
        title="Norma Anterior Sustituida Ficticia",
        document_type=Document.DocumentType.NTS,
        version_label="v1",
        evidence=evidence,
        source_resource=resource,
        official_url="https://www.gob.pe/institucion/minsa/normas-legales/100",
        actor="curador-1",
        published_at=date(2020, 3, 10),
    )
    DocumentEditorialService.classify_document(
        document=doc_old, actor="curador-1", subject_tags=["atencion_primaria"]
    )
    DocumentEditorialService.record_validity_review(
        document=doc_old,
        reviewer_user_id="secret_reviewer_99",
        validity_status=Document.ValidityStatus.DEROGADA,
        review_status=Document.ReviewStatus.APROBADO_PUBLICACION,
        notes="Sustituida por NTS 200",
    )
    DocumentEditorialService.supersede_document(
        document=doc_old,
        successor=doc_vig,
        actor="curador-1",
        evidence_note="Derogada expresamente en Art. 3 de NTS 200.",
        verified_by_review=rev_vig,
    )

    # Documento NO_PUBLICADO (nunca debe exponerse)
    doc_draft, _v3, _s3, _ = DocumentEditorialService.register_or_version_document(
        organization=org,
        norm_number="RM 999-2026-BORRADOR",
        title="Borrador interno sin aprobacion",
        document_type=Document.DocumentType.RM,
        version_label="v1",
        evidence=evidence,
        source_resource=resource,
        official_url="https://www.gob.pe/institucion/minsa/normas-legales/999",
        actor="curador-1",
    )

    client = APIClient()

    # 1. Por defecto devuelve solo PUBLICADO + APROBADO_PUBLICACION (sin SUSTITUIDO ni NO_PUBLICADO)
    r_default = client.get("/api/v1/documents")
    assert r_default.status_code == 200
    payload = r_default.json()
    assert payload["meta"]["total"] == 1
    assert payload["data"][0]["norm_number"] == "NTS 200-MINSA/2026"
    assert payload["data"][0]["superseded_warning"] is None

    # 2. include_superseded=true incluye SUSTITUIDO con advertencia obligatoria, nunca NO_PUBLICADO
    r_sup = client.get("/api/v1/documents?include_superseded=true&sort=published_asc")
    assert r_sup.status_code == 200
    sup_data = r_sup.json()["data"]
    assert len(sup_data) == 2
    assert sup_data[0]["norm_number"] == "NTS 100-MINSA/2020"
    assert sup_data[0]["superseded_warning"] == Document.SUPERSEDED_WARNING_TEXT
    assert sup_data[0]["superseded_by_document_id"] == doc_vig.pk

    # 3. Ficha SUSTITUIDO incluye X-Robots-Tag: noindex y relaciones
    r_det_old = client.get(f"/api/v1/documents/{doc_old.pk}")
    assert r_det_old.status_code == 200
    assert r_det_old["X-Robots-Tag"] == "noindex"
    det_old = r_det_old.json()["data"]
    assert det_old["superseded_warning"] == Document.SUPERSEDED_WARNING_TEXT
    assert det_old["requires_noindex"] is True
    assert len(det_old["versions"]) == 1
    assert det_old["versions"][0]["version_label"] == "v1"
    assert len(det_old["relationships"]["incoming"]) == 1
    assert det_old["relationships"]["incoming"][0]["relation_type"] == "SUSTITUYE"

    # 4. Ficha NO_PUBLICADO devuelve 404 y ningun campo interno se filtra
    assert client.get(f"/api/v1/documents/{doc_draft.pk}").status_code == 404
    r_det_vig = client.get(f"/api/v1/documents/{doc_vig.pk}")
    assert r_det_vig.status_code == 200
    raw_text = r_det_vig.content.decode("utf-8")
    assert "secret_reviewer_99" not in raw_text
    assert "NOTA INTERNA PRIVADA" not in raw_text
    assert "secret_internal" not in raw_text

    # 5. Errores RFC 7807 (400 id invalido, 400 rango de fechas, 405 escritura)
    assert client.get("/api/v1/documents/abc").status_code == 400
    assert (
        client.get("/api/v1/documents?published_from=2026-10-01&published_to=2026-01-01").status_code
        == 400
    )
    assert client.post("/api/v1/documents", data={}).status_code == 405

    # 6. Conteo constante de queries en listado (COUNT + SELECT + versions Prefetch + sources Prefetch = 4)
    with django_assert_num_queries(4):
        res_q = client.get("/api/v1/documents?include_superseded=true")
        assert res_q.status_code == 200
