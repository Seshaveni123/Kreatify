import uuid
from django.db import models
from apps.workspaces.models import Workspace


class ContentCalendarItem(models.Model):
    STATUS_CHOICES = [
        ("idea", "Idea"),
        ("draft", "Draft"),
        ("in_production", "In Production"),
        ("ready", "Ready"),
        ("scheduled", "Scheduled"),
        ("published", "Published"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="calendar_items")
    title = models.CharField(max_length=200)
    content_format = models.CharField(max_length=30, default="REEL")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="idea")
    scheduled_for = models.DateField(db_index=True)
    campaign_name = models.CharField(max_length=150, blank=True)
    notes = models.TextField(blank=True)
    reminder_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["scheduled_for", "-created_at"]
