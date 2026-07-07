from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from process_cards.models import ProcessCard
from process_cards.serializers import ProcessCardSerializer
from process_cards.services.export_service import ExportService
from process_cards.services.process_card_generator import ProcessCardGenerator


class ProcessCardViewSet(viewsets.ModelViewSet):
    queryset = ProcessCard.objects.prefetch_related("reference_files").select_related(
        "template"
    )
    serializer_class = ProcessCardSerializer
    http_method_names = ["get", "post", "put"]

    @action(detail=True, methods=["post"])
    def generate(self, request, pk=None):
        process_card = self.get_object()
        generated_content = ProcessCardGenerator().generate(process_card)
        process_card.generated_content = generated_content
        process_card.status = "generated"
        process_card.save(update_fields=["generated_content", "status", "updated_at"])
        serializer = self.get_serializer(process_card)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["get"], url_path="export-word")
    def export_word(self, request, pk=None):
        process_card = self.get_object()
        file_url = ExportService().export_word(process_card)
        return Response({"file_url": request.build_absolute_uri(file_url)})

    @action(detail=True, methods=["get"], url_path="export-excel")
    def export_excel(self, request, pk=None):
        process_card = self.get_object()
        file_url = ExportService().export_excel(process_card)
        return Response({"file_url": request.build_absolute_uri(file_url)})
