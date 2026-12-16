"""Vistas administrativas del flujo de revision editorial humana (F7).

Reglas de seguridad y gobernanza:
- Montadas sobre `EstablishmentAdmin.get_urls()` envueltas en `admin_site.admin_view(...)`.
- Exigen autenticacion staff + permiso explicito `establishments.can_review_establishments`
  en el servidor (nunca se depende solo de ocultar controles en la UI).
- No debilitan `StrictlyReadOnlyGovernanceAdmin` ni habilitan acciones masivas de aprobacion.
- Toda decision delega atomicamente en `EstablishmentEditorialService.record_editorial_decision(...)`,
  sin publicar registros ni alterar `Evidence` originales.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

from django import forms
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import CharField, Count, OuterRef, Prefetch, Q, Subquery
from django.db.models.functions import Cast
from django.http import HttpRequest, HttpResponse, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from apps.audit.models import AuditEvent
from apps.establishments.editorial import (
    EDITORIAL_RATIONALE_MAX_LENGTH,
    EDITORIAL_RATIONALE_MIN_LENGTH,
    EDITORIAL_REVIEW_PERMISSION,
    EditorialAuthorizationError,
    EditorialDecision,
    EditorialTransitionError,
    EstablishmentEditorialService,
)
from apps.establishments.models import Address, Establishment, GeographicLocation
from apps.ingestion.freshness import SourceFreshnessChecker
from apps.ingestion.promotion import BLOCKING_VALIDATION_ISSUE_CODES
from apps.validation.models import Review, ValidationIssue

QUEUE_PAGE_SIZE = 20

PENDING_EDITORIAL_STATUSES: tuple[str, ...] = (
    Establishment.EditorialStatus.VALIDADO_TECNICAMENTE,
    Establishment.EditorialStatus.EN_REVISION_MANUAL,
)

DECISION_CHOICES: tuple[tuple[str, str], ...] = (
    (EditorialDecision.APROBAR_EDITORIAL.value, "Aprobar editorialmente (APROBACION_LOTE — no publica)"),
    (EditorialDecision.REQUIERE_CORRECCION.value, "Requiere correccion (EN_REVISION_MANUAL)"),
    (EditorialDecision.REQUIERE_EVIDENCIA.value, "Requiere evidencia adicional (EN_REVISION_MANUAL)"),
    (EditorialDecision.RECHAZAR_PUBLICACION.value, "Rechazar para publicacion (RETIRADO)"),
    (EditorialDecision.OCULTAR_PIN.value, "Ocultar pin geografico (is_mappable=False)"),
)


class EditorialDecisionForm(forms.Form):
    decision = forms.ChoiceField(
        label="Decision editorial",
        choices=DECISION_CHOICES,
        required=True,
    )
    rationale = forms.CharField(
        label="Justificacion obligatoria",
        min_length=EDITORIAL_RATIONALE_MIN_LENGTH,
        max_length=EDITORIAL_RATIONALE_MAX_LENGTH,
        required=True,
        widget=forms.Textarea(attrs={"rows": 4, "cols": 72}),
    )
    supporting_source_url = forms.URLField(
        label="URL de evidencia o fuente de respaldo (opcional)",
        required=False,
        max_length=1000,
        assume_scheme="https",
    )
    expected_editorial_status = forms.CharField(
        required=True,
        widget=forms.HiddenInput(),
        error_messages={"required": "Falta el estado editorial esperado; recarga la ficha antes de decidir."},
    )
    expected_evidence_id = forms.IntegerField(
        required=True,
        widget=forms.HiddenInput(),
        error_messages={"required": "Falta la evidencia esperada; recarga la ficha antes de decidir."},
    )

    def clean_rationale(self) -> str:
        value = (self.cleaned_data.get("rationale") or "").strip()
        if len(value) < EDITORIAL_RATIONALE_MIN_LENGTH:
            raise forms.ValidationError(
                f"La justificacion editorial es obligatoria (minimo {EDITORIAL_RATIONALE_MIN_LENGTH} caracteres)."
            )
        return value

    def clean_supporting_source_url(self) -> str:
        url = (self.cleaned_data.get("supporting_source_url") or "").strip()
        if not url:
            return ""
        parsed = urlparse(url)
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
            raise forms.ValidationError("Solo se permiten URLs http:// o https://.")
        return url


def _require_editorial_reviewer(request: HttpRequest) -> None:
    user = getattr(request, "user", None)
    if (
        user is None
        or not user.is_authenticated
        or not user.is_active
        or not user.is_staff
        or not user.has_perm(EDITORIAL_REVIEW_PERMISSION)
    ):
        raise PermissionDenied(
            "Se requiere el permiso administrativo de revision editorial (establishments.can_review_establishments)."
        )


def _base_queue_queryset():
    est_id_match = Q(entity_id=OuterRef("cod_ipress")) | Q(
        entity_id=Cast(OuterRef("pk"), output_field=CharField())
    )
    open_issues_subquery = (
        ValidationIssue.objects.filter(
            est_id_match,
            entity_type="Establishment",
            status__in=[ValidationIssue.Status.ABIERTA, ValidationIssue.Status.EN_REVISION],
        )
        .values("entity_type")
        .annotate(c=Count("id"))
        .values("c")[:1]
    )
    blocking_issues_subquery = (
        ValidationIssue.objects.filter(
            est_id_match,
            entity_type="Establishment",
            status__in=[ValidationIssue.Status.ABIERTA, ValidationIssue.Status.EN_REVISION],
            issue_code__in=BLOCKING_VALIDATION_ISSUE_CODES,
        )
        .values("entity_type")
        .annotate(c=Count("id"))
        .values("c")[:1]
    )
    return (
        Establishment.objects.select_related(
            "source",
            "organization",
            "establishment_type",
            "primary_evidence",
            "primary_evidence__ingestion_run",
        )
        .prefetch_related(
            Prefetch(
                "locations",
                queryset=GeographicLocation.objects.filter(is_current=True),
                to_attr="current_locations",
            ),
            Prefetch(
                "addresses",
                queryset=Address.objects.filter(is_current=True).select_related("administrative_area"),
                to_attr="current_addresses",
            ),
        )
        .annotate(
            open_issues_count=Subquery(open_issues_subquery),
            blocking_issues_count=Subquery(blocking_issues_subquery),
        )
        .order_by("cod_ipress", "pk")
    )


def editorial_review_queue_view(model_admin: Any, request: HttpRequest) -> HttpResponse:
    if request.method != "GET":
        return HttpResponseNotAllowed(["GET"])
    _require_editorial_reviewer(request)

    qs = _base_queue_queryset()

    editorial_status = (request.GET.get("editorial_status") or "PENDING").strip()
    confidence_state = (request.GET.get("confidence_state") or "").strip()
    has_issues = (request.GET.get("has_issues") or "").strip()
    query = (request.GET.get("q") or "").strip()

    valid_statuses = {choice[0] for choice in Establishment.EditorialStatus.choices}
    if editorial_status not in {"PENDING", "ALL"} and editorial_status not in valid_statuses:
        editorial_status = "PENDING"

    if editorial_status == "PENDING":
        qs = qs.filter(editorial_status__in=PENDING_EDITORIAL_STATUSES)
    elif editorial_status != "ALL":
        qs = qs.filter(editorial_status=editorial_status)

    valid_conf = {choice[0] for choice in GeographicLocation.ConfidenceState.choices}
    if confidence_state not in valid_conf:
        confidence_state = ""
    if confidence_state:
        qs = qs.filter(locations__is_current=True, locations__confidence_state=confidence_state).distinct()

    if has_issues not in {"", "open", "blocking"}:
        has_issues = ""
    if has_issues == "open":
        qs = qs.filter(open_issues_count__gt=0)
    elif has_issues == "blocking":
        qs = qs.filter(blocking_issues_count__gt=0)

    if query:
        qs = qs.filter(Q(cod_ipress__icontains=query) | Q(name__icontains=query))

    paginator = Paginator(qs, QUEUE_PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get("page") or 1)

    rows = []
    for est in page_obj.object_list:
        loc = est.current_locations[0] if getattr(est, "current_locations", None) else None
        addr = est.current_addresses[0] if getattr(est, "current_addresses", None) else None
        is_suspicious_geo = bool(
            loc
            and (
                not loc.is_mappable
                or loc.crosses_ubigeo
                or loc.cluster_size >= 5
                or loc.corroboration_result in {"MISMATCH_OTHER_DISTRICT", "MISMATCH_OUTSIDE_ALL", "INVALID_COORDS"}
            )
        )
        rows.append(
            {
                "establishment": est,
                "location": loc,
                "address": addr,
                "open_issues_count": est.open_issues_count or 0,
                "blocking_issues_count": est.blocking_issues_count or 0,
                "is_suspicious_geo": is_suspicious_geo,
                "detail_url": reverse(
                    "admin:establishments_establishment_editorial_detail",
                    args=[est.pk],
                ),
            }
        )

    context = {
        **model_admin.admin_site.each_context(request),
        "title": "Cola de revision editorial — Establecimientos (F7)",
        "rows": rows,
        "page_obj": page_obj,
        "total_count": paginator.count,
        "editorial_status": editorial_status,
        "confidence_state": confidence_state,
        "has_issues": has_issues,
        "query": query,
        "editorial_status_choices": Establishment.EditorialStatus.choices,
        "confidence_state_choices": GeographicLocation.ConfidenceState.choices,
        "public_catalog_enabled": bool(getattr(settings, "SANVIA_PUBLIC_CATALOG_ENABLED", False)),
    }
    return render(request, "admin/establishments/editorial_queue.html", context)


def editorial_review_detail_view(
    model_admin: Any,
    request: HttpRequest,
    object_id: str,
) -> HttpResponse:
    if request.method not in {"GET", "POST"}:
        return HttpResponseNotAllowed(["GET", "POST"])
    _require_editorial_reviewer(request)

    est = get_object_or_404(
        Establishment.objects.select_related(
            "source",
            "organization",
            "establishment_type",
            "primary_evidence",
            "primary_evidence__ingestion_run",
        ),
        pk=object_id,
    )

    if request.method == "POST":
        form = EditorialDecisionForm(request.POST)
        if form.is_valid():
            service = EstablishmentEditorialService()
            try:
                outcome = service.record_editorial_decision(
                    est,
                    reviewer_user=request.user,
                    decision=form.cleaned_data["decision"],
                    rationale=form.cleaned_data["rationale"],
                    supporting_source_url=form.cleaned_data.get("supporting_source_url") or "",
                    expected_editorial_status=form.cleaned_data.get("expected_editorial_status") or None,
                    expected_evidence_id=form.cleaned_data.get("expected_evidence_id"),
                )
            except (EditorialAuthorizationError, EditorialTransitionError) as exc:
                form.add_error(None, str(exc))
            else:
                messages.success(
                    request,
                    f"Decision editorial registrada ({outcome.operation}) — Review #{outcome.review_id}, "
                    f"AuditEvent #{outcome.audit_event_id}. Sin publicacion ciudadana.",
                )
                return redirect(
                    reverse("admin:establishments_establishment_editorial_detail", args=[est.pk])
                )
    else:
        form = EditorialDecisionForm(
            initial={
                "expected_editorial_status": est.editorial_status,
                "expected_evidence_id": est.primary_evidence_id,
            }
        )

    current_loc = est.locations.filter(is_current=True).first()
    current_addr = est.addresses.filter(is_current=True).select_related("administrative_area").first()
    est_entity_ids = [est.cod_ipress, str(est.pk)]
    issues = list(
        ValidationIssue.objects.filter(entity_type="Establishment", entity_id__in=est_entity_ids).order_by(
            "-detected_at", "-id"
        )
    )
    location_ids = [str(pk) for pk in est.locations.values_list("pk", flat=True)]
    reviews = list(
        Review.objects.filter(
            Q(entity_type="Establishment", entity_id__in=est_entity_ids)
            | Q(entity_type="GeographicLocation", entity_id__in=[*est_entity_ids, *location_ids])
        )
        .select_related("reviewer_user", "validation_issue")
        .order_by("-reviewed_at", "-id")
    )
    audit_events = list(
        AuditEvent.objects.filter(
            Q(entity_type="Establishment", entity_id__in=est_entity_ids)
            | Q(entity_type="GeographicLocation", entity_id__in=[*est_entity_ids, *location_ids])
        )
        .select_related("review", "ingestion_run")
        .order_by("-occurred_at", "-id")[:50]
    )

    freshness_reports = SourceFreshnessChecker().evaluate_all_active(
        source_code=est.source.code,
        record_audit=False,
    )

    is_suspicious_geo = bool(
        current_loc
        and (
            not current_loc.is_mappable
            or current_loc.crosses_ubigeo
            or current_loc.cluster_size >= 5
            or current_loc.corroboration_result in {"MISMATCH_OTHER_DISTRICT", "MISMATCH_OUTSIDE_ALL", "INVALID_COORDS"}
        )
    )

    context = {
        **model_admin.admin_site.each_context(request),
        "title": f"Revision editorial — {est.cod_ipress} {est.name}",
        "establishment": est,
        "current_location": current_loc,
        "current_address": current_addr,
        "is_suspicious_geo": is_suspicious_geo,
        "issues": issues,
        "reviews": reviews,
        "audit_events": audit_events,
        "freshness_reports": freshness_reports,
        "form": form,
        "queue_url": reverse("admin:establishments_establishment_editorial_queue"),
        "public_catalog_enabled": bool(getattr(settings, "SANVIA_PUBLIC_CATALOG_ENABLED", False)),
    }
    return render(request, "admin/establishments/editorial_detail.html", context)
