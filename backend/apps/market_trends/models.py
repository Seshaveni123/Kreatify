import uuid
from django.db import models
from apps.workspaces.models import Workspace


class CompetitorAccount(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="competitors")
    username = models.CharField(max_length=120)
    industry = models.CharField(max_length=60, default="Lifestyle")
    followers_count_observed = models.PositiveIntegerField(default=0)
    posting_frequency_per_week = models.DecimalField(max_digits=4, decimal_places=1, default=3.0)
    avg_engagement_estimated = models.DecimalField(max_digits=5, decimal_places=2, default=3.5)
    top_categories = models.JSONField(default=list, blank=True)
    public_brand_collabs = models.JSONField(default=list, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("workspace", "username")


class MarketTrend(models.Model):
    DIRECTION_CHOICES = [
        ("rising", "Rising"),
        ("seasonal", "Seasonal"),
        ("declining", "Declining"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    industry = models.CharField(max_length=60, db_index=True)
    topic = models.CharField(max_length=160)
    keyword = models.CharField(max_length=100)
    direction = models.CharField(max_length=20, choices=DIRECTION_CHOICES, default="rising")
    search_interest_score = models.PositiveIntegerField(default=75)
    relevance_score = models.PositiveIntegerField(default=80)
    source_adapter = models.CharField(max_length=80, default="curated_industry_adapter")
    summary = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-relevance_score", "-search_interest_score"]
