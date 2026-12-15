"""Rutas REST v1 de solo lectura para la biblioteca documental y normativa (F5)."""

from django.urls import path

from apps.documents.api_views import DocumentDetailAPIView, DocumentListAPIView

urlpatterns = [
    path("documents", DocumentListAPIView.as_view(), name="api-v1-documents-list"),
    path(
        "documents/<str:document_id>",
        DocumentDetailAPIView.as_view(),
        name="api-v1-documents-detail",
    ),
]
