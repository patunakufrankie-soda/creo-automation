from rest_framework import serializers

from process_cards.models import KnowledgeFile, ProcessCard

from .knowledge_file import KnowledgeFileSerializer
from .process_card_template import ProcessCardTemplateSerializer


class ProcessCardSerializer(serializers.ModelSerializer):
    template_detail = ProcessCardTemplateSerializer(source="template", read_only=True)
    reference_file_details = KnowledgeFileSerializer(
        source="reference_files", many=True, read_only=True
    )
    reference_files = serializers.PrimaryKeyRelatedField(
        queryset=KnowledgeFile.objects.all(), many=True, required=False
    )

    class Meta:
        model = ProcessCard
        fields = [
            "id",
            "part_name",
            "drawing_no",
            "material",
            "blank_size",
            "finished_size",
            "quantity",
            "part_type",
            "feature_description",
            "features",
            "precision_requirement",
            "surface_requirement",
            "special_requirement",
            "template",
            "template_detail",
            "reference_files",
            "reference_file_details",
            "generated_content",
            "final_content",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "generated_content", "created_at", "updated_at"]

    def create(self, validated_data):
        reference_files = validated_data.pop("reference_files", [])
        instance = ProcessCard.objects.create(**validated_data)
        if reference_files:
            instance.reference_files.set(reference_files)
        return instance

    def update(self, instance, validated_data):
        reference_files = validated_data.pop("reference_files", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if reference_files is not None:
            instance.reference_files.set(reference_files)
        return instance

    def validate_features(self, value):
        if value in (None, ""):
            return []
        if not isinstance(value, list):
            raise serializers.ValidationError("features 必须是列表")

        field_type_map = {
            "type": str,
            "name": str,
            "spec": str,
            "params": dict,
            "position": dict,
            "raw": dict,
        }

        for index, feature in enumerate(value):
            if not isinstance(feature, dict):
                raise serializers.ValidationError(f"features[{index}] 必须是对象")

            for field_name, expected_type in field_type_map.items():
                field_value = feature.get(field_name)
                if field_value is not None and not isinstance(field_value, expected_type):
                    type_label = "字符串" if expected_type is str else "对象"
                    raise serializers.ValidationError(
                        f"features[{index}].{field_name} 必须是{type_label}"
                    )

        return value
