from django.contrib import admin

from process_cards.models import KnowledgeFile, ProcessCard, ProcessCardTemplate


@admin.register(ProcessCardTemplate)
class ProcessCardTemplateAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "template_type", "is_active", "created_at")
    search_fields = ("name", "description")
    list_filter = ("template_type", "is_active")


@admin.register(KnowledgeFile)
class KnowledgeFileAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "file_type", "category", "created_at")
    search_fields = ("name", "parsed_text")
    list_filter = ("file_type", "category")


@admin.register(ProcessCard)
class ProcessCardAdmin(admin.ModelAdmin):
    list_display = ("id", "part_name", "drawing_no", "status", "created_at")
    search_fields = ("part_name", "drawing_no", "feature_description")
    list_filter = ("status", "part_type")
    filter_horizontal = ("reference_files",)
