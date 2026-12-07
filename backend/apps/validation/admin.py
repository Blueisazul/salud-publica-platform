from django.contrib import admin

from .models import Review, ValidationIssue

admin.site.register(ValidationIssue)
admin.site.register(Review)
