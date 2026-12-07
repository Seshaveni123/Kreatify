import uuid
from django.db import models
from apps.workspaces.models import Workspace


class ContentRecommendation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="recommendations")
    suggested_topic = models.CharField(max_length=200)
    target_audience = models.CharField(max_length=150)
    content_format = models.CharField(max_length=40, default="REEL")
    trend_evidence = models.TextField()
    historical_evidence = models.TextField()
    suggested_hook = models.CharField(max_length=255)
    suggested_cta = models.CharField(max_length=200)
    priority_score = models.PositiveIntegerField(default=80)
    status = models.CharField(max_length=30, default="active")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-priority_score", "-created_at"]
