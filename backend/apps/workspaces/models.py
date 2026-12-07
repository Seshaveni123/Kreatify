import uuid
from django.conf import settings
from django.db import models
from apps.accounts.models import UserRole


class Workspace(models.Model):
    TYPE_CHOICES = [("creator", "Creator Workspace"), ("agency", "Agency Workspace")]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=150)
    slug = models.SlugField(max_length=160, unique=True)
    workspace_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="creator")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_workspaces")
    currency = models.CharField(max_length=10, default="INR")
    industry = models.CharField(max_length=60, default="Lifestyle")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class WorkspaceMembership(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="workspace_memberships")
    role = models.CharField(max_length=32, choices=UserRole.choices, default=UserRole.CREATOR)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("workspace", "user")
        indexes = [models.Index(fields=["workspace", "user", "is_active"])]

    def __str__(self):
        return f"{self.user.email} @ {self.workspace.name} ({self.role})"


class PricingPlan(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)
    tagline = models.CharField(max_length=160)
    monthly_price_inr = models.DecimalField(max_digits=10, decimal_places=2)
    annual_price_inr = models.DecimalField(max_digits=10, decimal_places=2)
    features = models.JSONField(default=list)
    is_highlighted = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order"]
