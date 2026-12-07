from django.contrib import admin

from .models import (
    Address,
    AdministrativeArea,
    Establishment,
    EstablishmentType,
    GeographicLocation,
    Organization,
)

admin.site.register(Organization)
admin.site.register(EstablishmentType)
admin.site.register(AdministrativeArea)
admin.site.register(Establishment)
admin.site.register(Address)
admin.site.register(GeographicLocation)
