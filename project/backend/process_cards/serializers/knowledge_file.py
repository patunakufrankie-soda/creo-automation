from rest_framework import serializers

from process_cards.models import KnowledgeFile
from process_cards.services.knowledge_file_service import KnowledgeFileService


class KnowledgeFileSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = KnowledgeFile
        fields = [
            "id",
            "name",
            "file",
            "file_url",
            "file_type",
            "parsed_text",
            "category",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "file_type",
            "parsed_text",
            "created_at",
            "updated_at",
            "file_url",
        ]

    def validate_file(self, value):
        suffix = value.name.split(".")[-1].lower()
        if suffix not in {"docx", "xlsx", "pdf", "txt"}:
            raise serializers.ValidationError(
                "Only docx, xlsx, pdf and txt files are supported."
            )
        return value

    def create(self, validated_data):
        uploaded_file = validated_data["file"]
        validated_data["file_type"] = uploaded_file.name.split(".")[-1].lower()
        instance = KnowledgeFile.objects.create(**validated_data)
        KnowledgeFileService.parse_and_save(instance)
        return instance

    def update(self, instance, validated_data):
        uploaded_file = validated_data.get("file")
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if uploaded_file is not None:
            KnowledgeFileService.set_file_metadata(instance)
        instance.save()
        if uploaded_file is not None:
            KnowledgeFileService.parse_and_save(instance)
        return instance

    def get_file_url(self, obj):
        request = self.context.get("request")
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return obj.file.url if obj.file else ""
