import uuid
from django.db import models
from apps.workspaces.models import Workspace


class PredictionRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="predictions")
    media_type = models.CharField(max_length=30, default="REEL")
    category = models.CharField(max_length=60, default="Education")
    caption = models.TextField()
    duration_seconds = models.PositiveIntegerField(default=30)
    hashtags_count = models.PositiveIntegerField(default=5)
    algorithm = models.CharField(max_length=40, default="xgboost")
    status = models.CharField(max_length=40, default="trained")
    predicted_views = models.PositiveIntegerField(default=0)
    expected_engagement_rate = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    evaluation_metrics = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
