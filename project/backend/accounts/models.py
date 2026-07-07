from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Department(models.TextChoices):
        DESIGN = "design", "设计部"
        PROCESS = "process", "工艺部"
        PRODUCTION = "production", "生产部"
        QUALITY = "quality", "品质部"
        MANAGEMENT = "management", "管理部门"

    class Role(models.TextChoices):
        ADMIN = "admin", "管理员"
        ENGINEER = "engineer", "工程师"
        OPERATOR = "operator", "操作员"
        VIEWER = "viewer", "只读用户"

    phone = models.CharField(
        "手机号", max_length=20, unique=True, null=True, blank=True
    )
    avatar = models.ImageField("头像", upload_to="avatars/", blank=True)
    department = models.CharField(
        "部门", max_length=30, choices=Department.choices, blank=True
    )
    role = models.CharField(
        "角色", max_length=20, choices=Role.choices, default=Role.ENGINEER
    )

    class Meta:
        verbose_name = "用户"
        verbose_name_plural = "用户"
        ordering = ["-date_joined"]

    def __str__(self):
        return self.get_full_name() or self.username
