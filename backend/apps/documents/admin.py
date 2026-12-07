from django.contrib import admin

from .models import Document, DocumentSource, DocumentVersion, NormativeRelationship

admin.site.register(Document)
admin.site.register(DocumentVersion)
admin.site.register(DocumentSource)
admin.site.register(NormativeRelationship)
