from django.db import models


class KnowledgeFile(models.Model):
    FILE_TYPE_CHOICES = [
        ("docx", "DOCX"),
        ("xlsx", "XLSX"),
        ("pdf", "PDF"),
        ("txt", "TXT"),
    ]

    CATEGORY_CHOICES = [
        ("legacy_card", "Legacy Card"),
        ("process_knowledge", "Process Knowledge"),
        ("drawing", "Drawing"),
        ("cam_list", "CAM Toolpath List"),
        ("other", "Other"),
    ]

    name = models.CharField(max_length=255)
    file = models.FileField(upload_to="knowledge/")
    file_type = models.CharField(max_length=10, choices=FILE_TYPE_CHOICES)
    parsed_text = models.TextField(blank=True)
    category = models.CharField(
        max_length=30, choices=CATEGORY_CHOICES, default="other"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return str(self.name)
