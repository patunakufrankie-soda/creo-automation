from rest_framework import viewsets

from process_cards.models import KnowledgeFile
from process_cards.serializers import KnowledgeFileSerializer


class KnowledgeFileViewSet(viewsets.ModelViewSet):
    queryset = KnowledgeFile.objects.all()
    serializer_class = KnowledgeFileSerializer
    http_method_names = ["get", "post"]
