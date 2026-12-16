"""Entidades 5 a 10: Organization, EstablishmentType, AdministrativeArea,
Establishment, Address y GeographicLocation (docs/architecture/data-model.md).

Nota espacial (ADR-03 / ADR-04):
Las columnas nativas PostGIS (`geom_multipolygon` en `AdministrativeArea` y
`geom_point` en `GeographicLocation`, SRID 4326) y sus indices GiST se definen
en `postgis_extensions.sql` para validacion contra PostgreSQL + PostGIS reales.
No se simula PostGIS sobre SQLite en pruebas locales no espaciales.
"""

from __future__ import annotations

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

PERU_LAT_MIN = Decimal("-18.5")
PERU_LAT_MAX = Decimal("0.1")
PERU_LON_MIN = Decimal("-81.5")
PERU_LON_MAX = Decimal("-68.5")

ubigeo_validator = RegexValidator(
    regex=r"^\d{2}(\d{2}(\d{2})?)?$",
    message="ubigeo_code debe tener 2 (DEP), 4 (PROV) o 6 (DIST) digitos numericos.",
)

cod_ipress_validator = RegexValidator(
    regex=r"^\d{8}$",
    message="cod_ipress debe tener exactamente 8 digitos con ceros a la izquierda.",
)


class Organization(models.Model):
    """Institucion administradora de IPRESS o emisora normativa (Entidad 5)."""

    class SectorType(models.TextChoices):
        PUBLICO = "PUBLICO", "Publico"
        PRIVADO = "PRIVADO", "Privado"
        MIXTO = "MIXTO", "Mixto"

    class Level(models.TextChoices):
        NACIONAL = "NACIONAL", "Nacional"
        REGIONAL = "REGIONAL", "Regional"
        LOCAL = "LOCAL", "Local"

    name = models.CharField(max_length=255, unique=True)
    short_name = models.CharField(max_length=64, blank=True)
    sector_type = models.CharField(max_length=16, choices=SectorType.choices)
    level = models.CharField(max_length=16, choices=Level.choices, default=Level.NACIONAL)

    class Meta:
        ordering = ["name"]
        verbose_name = "Organizacion"
        verbose_name_plural = "Organizaciones"

    def __str__(self) -> str:
        return self.short_name or self.name


class EstablishmentType(models.Model):
    """Catalogo normalizado de clasificacion/tipo/categoria IPRESS (Entidad 6)."""

    classification = models.CharField(max_length=512)
    facility_type = models.CharField(max_length=255)
    category_code = models.CharField(max_length=32)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["category_code", "classification"]
        constraints = [
            models.UniqueConstraint(
                fields=["classification", "facility_type", "category_code"],
                name="uq_establishment_type_combo",
            )
        ]
        indexes = [
            models.Index(fields=["category_code"], name="idx_est_type_category"),
        ]
        verbose_name = "Tipo de establecimiento"
        verbose_name_plural = "Tipos de establecimiento"

    def __str__(self) -> str:
        return f"{self.category_code} — {self.classification}"


class AdministrativeArea(models.Model):
    """Jerarquia oficial INEI/IGN de 3 niveles: DEP -> PROV -> DIST (Entidad 7).

    La columna espacial `geom_multipolygon` (geometry(MultiPolygon, 4326)) se
    aplica en PostgreSQL + PostGIS (ver `postgis_extensions.sql`) una vez
    autorizada la compuerta IGN (`DISTRITOS_LIMITES.zip`, actualmente diferida).
    """

    class Level(models.TextChoices):
        DEP = "DEP", "Departamento (2 digitos)"
        PROV = "PROV", "Provincia (4 digitos)"
        DIST = "DIST", "Distrito (6 digitos)"

    ubigeo_code = models.CharField(
        max_length=6,
        unique=True,
        validators=[ubigeo_validator],
    )
    level = models.CharField(max_length=8, choices=Level.choices)
    name = models.CharField(max_length=160)
    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="children",
    )
    geometry_source = models.CharField(max_length=128, blank=True)
    geometry_version_date = models.DateField(null=True, blank=True)
    geometry_sha256 = models.CharField(max_length=64, blank=True, default="")
    geometry_license = models.CharField(max_length=128, blank=True, default="")
    geometry_source_url = models.URLField(max_length=1000, blank=True, default="")
    geometry_srid = models.PositiveIntegerField(null=True, blank=True)
    geometry_is_valid = models.BooleanField(null=True, blank=True)

    class Meta:
        ordering = ["ubigeo_code"]
        indexes = [
            models.Index(fields=["level", "geometry_is_valid"], name="idx_admin_area_level_valid"),
        ]
        verbose_name = "Area administrativa (UBIGEO)"
        verbose_name_plural = "Areas administrativas (UBIGEO)"

    def clean(self) -> None:
        super().clean()
        expected_len = {
            self.Level.DEP: 2,
            self.Level.PROV: 4,
            self.Level.DIST: 6,
        }.get(self.level)
        if expected_len and len(self.ubigeo_code) != expected_len:
            raise ValidationError(
                {
                    "ubigeo_code": (
                        f"Nivel {self.level} exige ubigeo_code de {expected_len} digitos."
                    )
                }
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.ubigeo_code} ({self.level}) — {self.name}"


class Establishment(models.Model):
    """Entidad canonica del establecimiento sanitario (Entidad 8)."""

    class OperationalStatus(models.TextChoices):
        ACTIVO = "ACTIVO", "Activo"
        CIERRE_TEMPORAL = "CIERRE_TEMPORAL", "Cierre temporal"
        BAJA_PROVISIONAL = "BAJA_PROVISIONAL", "Baja provisional"
        BAJA_DEFINITIVA = "BAJA_DEFINITIVA", "Baja definitiva"

    class EditorialStatus(models.TextChoices):
        CAPTURADO_STAGING = "CAPTURADO_STAGING", "Capturado en staging"
        VALIDADO_TECNICAMENTE = "VALIDADO_TECNICAMENTE", "Validado tecnicamente"
        APROBACION_LOTE = "APROBACION_LOTE", "Pendiente de aprobacion de lote"
        EN_REVISION_MANUAL = "EN_REVISION_MANUAL", "En revision manual"
        PUBLICADO = "PUBLICADO", "Publicado"
        SUSTITUIDO = "SUSTITUIDO", "Sustituido"
        RETIRADO = "RETIRADO", "Retirado"

    source = models.ForeignKey(
        "sources.Source",
        on_delete=models.PROTECT,
        related_name="establishments",
    )
    origin_identifier = models.CharField(max_length=128)
    cod_ipress = models.CharField(
        max_length=8,
        unique=True,
        validators=[cod_ipress_validator],
    )
    name = models.CharField(max_length=255)
    establishment_type = models.ForeignKey(
        EstablishmentType,
        on_delete=models.PROTECT,
        related_name="establishments",
    )
    organization = models.ForeignKey(
        Organization,
        on_delete=models.PROTECT,
        related_name="establishments",
    )
    category_raw = models.CharField(max_length=64, blank=True)
    operational_status = models.CharField(
        max_length=24,
        choices=OperationalStatus.choices,
        default=OperationalStatus.ACTIVO,
    )
    editorial_status = models.CharField(
        max_length=32,
        choices=EditorialStatus.choices,
        default=EditorialStatus.CAPTURADO_STAGING,
    )
    phone_raw = models.CharField(max_length=128, blank=True)
    phone_normalized = models.CharField(max_length=64, blank=True)
    phone_is_placeholder = models.BooleanField(default=False)
    schedule_raw = models.CharField(max_length=255, blank=True)
    activity_start_date = models.DateField(null=True, blank=True)
    disa_name = models.CharField(max_length=160, blank=True)
    red_name = models.CharField(max_length=160, blank=True)
    microred_name = models.CharField(max_length=160, blank=True)
    is_publicly_visible = models.BooleanField(default=False)
    captured_at = models.DateTimeField(default=timezone.now)
    last_verified_at = models.DateTimeField(null=True, blank=True)
    primary_evidence = models.ForeignKey(
        "ingestion.Evidence",
        on_delete=models.PROTECT,
        related_name="primary_establishments",
    )

    class Meta:
        ordering = ["cod_ipress"]
        constraints = [
            models.CheckConstraint(
                condition=Q(is_publicly_visible=False)
                | (Q(operational_status="ACTIVO") & Q(editorial_status="PUBLICADO")),
                name="ck_est_public_requires_active_and_published",
            )
        ]
        indexes = [
            models.Index(
                fields=["is_publicly_visible", "operational_status", "editorial_status"],
                name="idx_est_visibility_status",
            )
        ]
        permissions = [
            (
                "can_review_establishments",
                "Puede revisar y registrar decisiones editoriales de establecimientos",
            ),
        ]
        verbose_name = "Establecimiento"
        verbose_name_plural = "Establecimientos"

    def clean(self) -> None:
        super().clean()
        if self.is_publicly_visible:
            if self.operational_status != self.OperationalStatus.ACTIVO:
                raise ValidationError(
                    {"is_publicly_visible": "Solo establecimientos ACTIVO pueden ser visibles publicamente."}
                )
            if self.editorial_status != self.EditorialStatus.PUBLICADO:
                raise ValidationError(
                    {"is_publicly_visible": "Un establecimiento no puede ser visible sin editorial_status=PUBLICADO."}
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.cod_ipress} — {self.name}"


class Address(models.Model):
    """Direccion original y normalizada vinculada a AdministrativeArea (Entidad 9)."""

    establishment = models.ForeignKey(
        Establishment,
        on_delete=models.PROTECT,
        related_name="addresses",
    )
    administrative_area = models.ForeignKey(
        AdministrativeArea,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="addresses",
    )
    address_raw = models.CharField(max_length=500, blank=True)
    address_normalized = models.CharField(max_length=500, blank=True)
    department_raw = models.CharField(max_length=120, blank=True)
    province_raw = models.CharField(max_length=120, blank=True)
    district_raw = models.CharField(max_length=120, blank=True)
    ubigeo_raw = models.CharField(max_length=16, blank=True)
    is_current = models.BooleanField(default=True)
    evidence = models.ForeignKey(
        "ingestion.Evidence",
        on_delete=models.PROTECT,
        related_name="addresses",
    )

    class Meta:
        ordering = ["-is_current", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["establishment"],
                condition=Q(is_current=True),
                name="uq_addr_one_current_per_establishment",
            )
        ]
        indexes = [
            models.Index(fields=["ubigeo_raw"], name="idx_addr_ubigeo_raw"),
        ]
        verbose_name = "Direccion"
        verbose_name_plural = "Direcciones"

    def __str__(self) -> str:
        return f"{self.establishment.cod_ipress} — {self.address_normalized or self.address_raw}"


class GeographicLocation(models.Model):
    """Ubicacion geografica separando valores crudos de validados (Entidad 10).

    Preserva todas las reglas de ADR-04:
    - NORTE = Latitud, ESTE = Longitud (WGS84 EPSG:4326).
    - Prohibido publicar pines de estados dudosos o clusteres multi-UBIGEO.
    - La columna PostGIS `geom_point` (geometry(Point, 4326)) se define en
      `postgis_extensions.sql` para PostgreSQL + PostGIS reales.
    """

    class ConfidenceState(models.TextChoices):
        VERIFICADA_MANUALMENTE = "VERIFICADA_MANUALMENTE", "Verificada manualmente"
        COINCIDENTE_CON_DISTRITO = "COINCIDENTE_CON_DISTRITO", "Coincidente con distrito"
        DECLARADA_EN_PERU = "DECLARADA_EN_PERU", "Declarada en Peru (sin corroboracion distrital)"
        SIN_COORDENADAS = "SIN_COORDENADAS", "Sin coordenadas"
        COORDENADA_INVALIDA = "COORDENADA_INVALIDA", "Coordenada invalida"
        FUERA_DE_PERU = "FUERA_DE_PERU", "Fuera de Peru"
        INCONSISTENCIA_TERRITORIAL = "INCONSISTENCIA_TERRITORIAL", "Inconsistencia territorial / cluster"

    class PrecisionLevel(models.TextChoices):
        EXACTA = "EXACTA", "Exacta"
        APROXIMADA = "APROXIMADA", "Aproximada"
        NINGUNA = "NINGUNA", "Ninguna"

    class CorroborationResult(models.TextChoices):
        NOT_EVALUATED = "NOT_EVALUATED", "No evaluada"
        MATCH = "MATCH", "Coincide dentro del distrito declarado (ST_Contains)"
        BOUNDARY_MATCH = "BOUNDARY_MATCH", "Coincide sobre el borde del distrito (ST_Covers)"
        MISMATCH_OTHER_DISTRICT = "MISMATCH_OTHER_DISTRICT", "Punto cae en otro distrito"
        MISMATCH_OUTSIDE_ALL = "MISMATCH_OUTSIDE_ALL", "Punto fuera de todos los poligonos"
        NO_COVERAGE = "NO_COVERAGE", "UBIGEO declarado sin cobertura poligonal"
        INVALID_COORDS = "INVALID_COORDS", "Coordenadas no elegibles para corroboracion"

    # Politica de confianza vigente (ADR-04 + decision del propietario F4-02):
    # DECLARADA_EN_PERU no se considera mapeable ni corroborada.
    MAPPABLE_CONFIDENCE_STATES = frozenset(
        {
            ConfidenceState.VERIFICADA_MANUALMENTE,
            ConfidenceState.COINCIDENTE_CON_DISTRITO,
        }
    )

    SPATIAL_ERROR_STATES = frozenset(
        {
            ConfidenceState.SIN_COORDENADAS,
            ConfidenceState.COORDENADA_INVALIDA,
            ConfidenceState.FUERA_DE_PERU,
            ConfidenceState.INCONSISTENCIA_TERRITORIAL,
        }
    )

    NON_MAPPABLE_STATES = frozenset(
        {
            ConfidenceState.DECLARADA_EN_PERU,
            ConfidenceState.SIN_COORDENADAS,
            ConfidenceState.COORDENADA_INVALIDA,
            ConfidenceState.FUERA_DE_PERU,
            ConfidenceState.INCONSISTENCIA_TERRITORIAL,
        }
    )

    establishment = models.ForeignKey(
        Establishment,
        on_delete=models.PROTECT,
        related_name="locations",
    )
    raw_norte_lat = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    raw_este_lon = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    validated_lat = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    validated_lon = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    confidence_state = models.CharField(
        max_length=32,
        choices=ConfidenceState.choices,
        default=ConfidenceState.SIN_COORDENADAS,
    )
    precision_level = models.CharField(
        max_length=16,
        choices=PrecisionLevel.choices,
        default=PrecisionLevel.NINGUNA,
    )
    cluster_id = models.CharField(max_length=64, blank=True)
    cluster_size = models.PositiveIntegerField(default=1)
    crosses_ubigeo = models.BooleanField(default=False)
    distance_to_declared_dept_km = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True
    )
    corroboration_source = models.CharField(max_length=128, blank=True)
    corroboration_polygon_version = models.CharField(max_length=64, blank=True, default="")
    corroboration_declared_ubigeo = models.CharField(max_length=6, blank=True, default="")
    corroboration_matched_ubigeo = models.CharField(max_length=6, blank=True, default="")
    corroboration_method = models.CharField(max_length=32, blank=True, default="")
    corroboration_result = models.CharField(
        max_length=32,
        choices=CorroborationResult.choices,
        default=CorroborationResult.NOT_EVALUATED,
    )
    corroboration_checked_at = models.DateTimeField(null=True, blank=True)
    is_mappable = models.BooleanField(default=False)
    is_current = models.BooleanField(default=True)
    captured_at = models.DateTimeField(default=timezone.now)
    last_verified_at = models.DateTimeField(null=True, blank=True)
    evidence = models.ForeignKey(
        "ingestion.Evidence",
        on_delete=models.PROTECT,
        related_name="geographic_locations",
    )

    class Meta:
        ordering = ["-is_current", "-captured_at", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(is_mappable=False)
                | Q(
                    confidence_state__in=[
                        "VERIFICADA_MANUALMENTE",
                        "COINCIDENTE_CON_DISTRITO",
                    ]
                ),
                name="ck_geo_mappable_requires_corroborated_state",
            ),
            models.CheckConstraint(
                condition=Q(is_mappable=False)
                | (
                    Q(validated_lat__isnull=False, validated_lon__isnull=False)
                    | Q(raw_norte_lat__isnull=False, raw_este_lon__isnull=False)
                ),
                name="ck_geo_mappable_requires_coords",
            ),
            models.CheckConstraint(
                condition=Q(is_mappable=False) | Q(crosses_ubigeo=False),
                name="ck_geo_mappable_blocks_crosses_ubigeo",
            ),
            models.CheckConstraint(
                condition=Q(validated_lat__isnull=True, validated_lon__isnull=True)
                | Q(validated_lat__isnull=False, validated_lon__isnull=False),
                name="ck_geo_validated_pair_complete",
            ),
            models.CheckConstraint(
                condition=Q(validated_lat__isnull=True)
                | (
                    Q(validated_lat__gte=PERU_LAT_MIN)
                    & Q(validated_lat__lte=PERU_LAT_MAX)
                    & Q(validated_lon__gte=PERU_LON_MIN)
                    & Q(validated_lon__lte=PERU_LON_MAX)
                ),
                name="ck_geo_validated_within_peru",
            ),
            models.UniqueConstraint(
                fields=["establishment"],
                condition=Q(is_current=True),
                name="uq_geo_one_current_per_establishment",
            ),
        ]
        indexes = [
            models.Index(fields=["is_mappable", "confidence_state"], name="idx_geo_mappable_state"),
            models.Index(fields=["cluster_id"], name="idx_geo_cluster_id"),
            models.Index(fields=["establishment", "is_current"], name="idx_geo_est_current"),
            models.Index(fields=["corroboration_result"], name="idx_geo_corroboration_res"),
        ]
        verbose_name = "Ubicacion geografica"
        verbose_name_plural = "Ubicaciones geograficas"

    @property
    def effective_coordinates(self) -> tuple[Decimal, Decimal] | None:
        """Retorna (lat, lon) elegibles para PostGIS/mapa, o None si no cumple politica."""
        if not self.is_mappable or self.confidence_state not in self.MAPPABLE_CONFIDENCE_STATES:
            return None
        if self.crosses_ubigeo:
            return None
        if self.confidence_state == self.ConfidenceState.VERIFICADA_MANUALMENTE:
            lat, lon = self.validated_lat, self.validated_lon
        else:
            lat = self.validated_lat if self.validated_lat is not None else self.raw_norte_lat
            lon = self.validated_lon if self.validated_lon is not None else self.raw_este_lon
        if lat is None or lon is None:
            return None
        if lat == Decimal("0") and lon == Decimal("0"):
            return None
        if not (PERU_LAT_MIN <= lat <= PERU_LAT_MAX and PERU_LON_MIN <= lon <= PERU_LON_MAX):
            return None
        return (lat, lon)

    def clean(self) -> None:
        super().clean()

        has_val_lat = self.validated_lat is not None
        has_val_lon = self.validated_lon is not None
        if has_val_lat != has_val_lon:
            raise ValidationError(
                {"validated_lat": "validated_lat y validated_lon deben definirse conjuntamente."}
            )
        if has_val_lat and has_val_lon:
            if self.validated_lat == Decimal("0") and self.validated_lon == Decimal("0"):
                raise ValidationError(
                    {"validated_lat": "Coordenadas validadas no pueden ser (0, 0)."}
                )
            if not (
                PERU_LAT_MIN <= self.validated_lat <= PERU_LAT_MAX
                and PERU_LON_MIN <= self.validated_lon <= PERU_LON_MAX
            ):
                raise ValidationError(
                    {
                        "validated_lat": (
                            "Coordenadas validadas fuera del bounding box de Peru "
                            "(Lat [-18.5, 0.1], Lon [-81.5, -68.5])."
                        )
                    }
                )

        if self.confidence_state == self.ConfidenceState.VERIFICADA_MANUALMENTE:
            if not (has_val_lat and has_val_lon):
                raise ValidationError(
                    {
                        "validated_lat": (
                            "VERIFICADA_MANUALMENTE exige validated_lat y validated_lon."
                        )
                    }
                )
            if self.last_verified_at is None:
                raise ValidationError(
                    {"last_verified_at": "VERIFICADA_MANUALMENTE exige last_verified_at."}
                )

        if self.is_mappable:
            if self.confidence_state not in self.MAPPABLE_CONFIDENCE_STATES:
                raise ValidationError(
                    {
                        "is_mappable": (
                            f"Estado {self.confidence_state} no puede ser mapeable "
                            "(solo VERIFICADA_MANUALMENTE o COINCIDENTE_CON_DISTRITO)."
                        )
                    }
                )
            if self.crosses_ubigeo or (
                self.cluster_size >= 3
                and self.confidence_state != self.ConfidenceState.VERIFICADA_MANUALMENTE
            ):
                raise ValidationError(
                    {
                        "is_mappable": (
                            "Cluster multi-UBIGEO o >=3 sin verificacion manual no puede ser mapeable."
                        )
                    }
                )
            if self.effective_coordinates is None:
                raise ValidationError(
                    {
                        "is_mappable": (
                            "No puede ser mapeable sin coordenadas validas dentro del territorio peruano."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.establishment.cod_ipress} [{self.confidence_state} / map={self.is_mappable}]"
