from rest_framework import viewsets

from process_cards.models import ProcessCardTemplate
from process_cards.serializers import ProcessCardTemplateSerializer


class ProcessCardTemplateViewSet(viewsets.ModelViewSet):
    queryset = ProcessCardTemplate.objects.all()
    serializer_class = ProcessCardTemplateSerializer
    http_method_names = ["get", "post"]
