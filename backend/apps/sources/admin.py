from django.contrib import admin

from .models import Source, SourceResource


@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "institution", "license_type", "redistribution_allowed", "active")
    list_filter = ("license_type", "redistribution_allowed", "active")
    search_fields = ("code", "name", "institution")


@admin.register(SourceResource)
class SourceResourceAdmin(admin.ModelAdmin):
    list_display = ("source", "resource_identifier", "format", "expected_frequency", "robots_policy_checked_at")
    list_filter = ("format", "source")
    search_fields = ("resource_identifier", "canonical_url")
