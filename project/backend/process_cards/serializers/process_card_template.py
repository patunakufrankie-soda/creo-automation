from rest_framework import serializers

from process_cards.models import ProcessCardTemplate


class ProcessCardTemplateSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = ProcessCardTemplate
        fields = [
            "id",
            "name",
            "template_type",
            "file",
            "file_url",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at", "file_url"]

    def get_file_url(self, obj):
        request = self.context.get("request")
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return obj.file.url if obj.file else ""
