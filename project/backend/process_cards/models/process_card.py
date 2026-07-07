from django.db import models

from .knowledge_file import KnowledgeFile
from .process_card_template import ProcessCardTemplate


class ProcessCard(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("generated", "Generated"),
        ("reviewed", "Reviewed"),
    ]

    part_name = models.CharField(max_length=255)
    drawing_no = models.CharField(max_length=100, blank=True)
    material = models.CharField(max_length=100, blank=True)
    blank_size = models.CharField(max_length=100, blank=True)
    finished_size = models.CharField(max_length=100, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    part_type = models.CharField(max_length=100, blank=True)
    feature_description = models.TextField(blank=True)
    features = models.JSONField(default=list, blank=True)
    precision_requirement = models.TextField(blank=True)
    surface_requirement = models.TextField(blank=True)
    special_requirement = models.TextField(blank=True)
    template = models.ForeignKey(
        ProcessCardTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="process_cards",
    )
    reference_files = models.ManyToManyField(
        KnowledgeFile, blank=True, related_name="process_cards"
    )
    generated_content = models.JSONField(default=dict, blank=True)
    final_content = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.part_name} - {self.drawing_no or 'NO-DRAWING'}"
