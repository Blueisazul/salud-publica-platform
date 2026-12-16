"""Administracion endurecida en solo lectura para entidades del directorio (F4-02).

Cierra el bypass detectado en F4-01:
- Ningun usuario administrativo (ni superusuario) puede crear, editar, borrar ni
  ejecutar acciones masivas sobre Establishment, GeographicLocation, Address,
  AdministrativeArea, Organization o EstablishmentType desde Django Admin.
- Toda promocion Capa 1 -> Capa 2 debe pasar por `StagingPromotionService`.
- Toda verificacion geografica o transicion editorial Capa 2 -> Capa 3 debe pasar
  por `EstablishmentEditorialService` con `Review` humana y `AuditEvent`.
- Se conserva la lectura administrativa (`has_view_permission`) respetando
  permisos minimos de Django (`view_<model>`).
"""

from __future__ import annotations

from django.contrib import admin
from django.urls import path

from apps.audit.admin import StrictlyReadOnlyGovernanceAdmin

from .editorial_views import editorial_review_detail_view, editorial_review_queue_view
from .models import (
    Address,
    AdministrativeArea,
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)


@admin.register(Organization)
class OrganizationAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = ("id", "name", "short_name", "sector_type", "level")
    list_filter = ("sector_type", "level")
    search_fields = ("name", "short_name")


@admin.register(EstablishmentType)
class EstablishmentTypeAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = ("id", "category_code", "facility_type", "classification")
    list_filter = ("category_code",)
    search_fields = ("classification", "facility_type", "category_code")


@admin.register(AdministrativeArea)
class AdministrativeAreaAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "ubigeo_code",
        "level",
        "name",
        "parent",
        "geometry_source",
        "geometry_license",
        "geometry_srid",
        "geometry_is_valid",
    )
    list_filter = ("level", "geometry_source", "geometry_license", "geometry_is_valid")
    search_fields = ("ubigeo_code", "name", "geometry_sha256")


@admin.register(Establishment)
class EstablishmentAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "cod_ipress",
        "name",
        "operational_status",
        "editorial_status",
        "is_publicly_visible",
        "organization",
        "last_verified_at",
    )
    list_filter = ("operational_status", "editorial_status", "is_publicly_visible", "source")
    search_fields = ("cod_ipress", "name", "origin_identifier")

    def get_urls(self):
        custom_urls = [
            path(
                "editorial-queue/",
                self.admin_site.admin_view(lambda request: editorial_review_queue_view(self, request)),
                name="establishments_establishment_editorial_queue",
            ),
            path(
                "<int:object_id>/editorial-review/",
                self.admin_site.admin_view(
                    lambda request, object_id: editorial_review_detail_view(self, request, object_id)
                ),
                name="establishments_establishment_editorial_detail",
            ),
        ]
        return custom_urls + super().get_urls()


@admin.register(Address)
class AddressAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "id",
        "establishment",
        "ubigeo_raw",
        "district_raw",
        "is_current",
        "administrative_area",
    )
    list_filter = ("is_current", "department_raw")
    search_fields = ("establishment__cod_ipress", "ubigeo_raw", "address_normalized", "address_raw")


@admin.register(GeographicLocation)
class GeographicLocationAdmin(StrictlyReadOnlyGovernanceAdmin):
    list_display = (
        "id",
        "establishment",
        "confidence_state",
        "corroboration_result",
        "corroboration_matched_ubigeo",
        "precision_level",
        "is_mappable",
        "is_current",
        "cluster_id",
        "cluster_size",
        "crosses_ubigeo",
        "last_verified_at",
    )
    list_filter = (
        "confidence_state",
        "corroboration_result",
        "precision_level",
        "is_mappable",
        "is_current",
        "crosses_ubigeo",
    )
    search_fields = (
        "establishment__cod_ipress",
        "cluster_id",
        "corroboration_source",
        "corroboration_declared_ubigeo",
        "corroboration_matched_ubigeo",
    )
