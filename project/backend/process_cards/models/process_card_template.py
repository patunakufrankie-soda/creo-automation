from django.db import models


class ProcessCardTemplate(models.Model):
    TEMPLATE_TYPE_CHOICES = [
        ("word", "Word"),
        ("excel", "Excel"),
        ("other", "Other"),
    ]

    name = models.CharField(max_length=255)
    template_type = models.CharField(max_length=20, choices=TEMPLATE_TYPE_CHOICES)
    file = models.FileField(upload_to="templates/")
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return str(self.name)
