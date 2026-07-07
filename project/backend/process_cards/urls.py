from django.urls import include, path
from rest_framework.routers import DefaultRouter

from process_cards.views import (
    KnowledgeFileViewSet,
    ProcessCardTemplateViewSet,
    ProcessCardViewSet,
)


router = DefaultRouter()
router.register(r"templates", ProcessCardTemplateViewSet, basename="template")
router.register(r"knowledge-files", KnowledgeFileViewSet, basename="knowledge-file")
router.register(r"process-cards", ProcessCardViewSet, basename="process-card")

urlpatterns = [
    path("", include(router.urls)),
]
