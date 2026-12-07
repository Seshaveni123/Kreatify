import uuid
from django.db import models
from apps.brands.models import Brand, CollaborationDeal
from apps.workspaces.models import Workspace


class Campaign(models.Model):
    STATUS_CHOICES = [
        ("planning", "Planning"),
        ("active", "Active"),
        ("completed", "Completed"),
        ("on_hold", "On Hold"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="campaigns")
    brand = models.ForeignKey(Brand, on_delete=models.CASCADE, related_name="campaigns")
    collaboration_deal = models.ForeignKey(
        CollaborationDeal, on_delete=models.SET_NULL, null=True, blank=True, related_name="campaigns"
    )
    name = models.CharField(max_length=200)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    goal_views = models.PositiveIntegerField(default=50000)
    actual_views = models.PositiveIntegerField(default=0)
    actual_reach = models.PositiveIntegerField(default=0)
    actual_engagement = models.PositiveIntegerField(default=0)
    actual_shares = models.PositiveIntegerField(default=0)
    actual_saves = models.PositiveIntegerField(default=0)
    link_clicks = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Deliverable(models.Model):
    TYPE_CHOICES = [
        ("reel", "Instagram Reel"),
        ("post", "Instagram Post"),
        ("story", "Story"),
        ("carousel", "Carousel"),
        ("video", "Video"),
        ("other", "Other"),
    ]
    STATUS_CHOICES = [
        ("planned", "Planned"),
        ("in_production", "In Production"),
        ("in_review", "In Review"),
        ("revision_requested", "Revision Requested"),
        ("approved", "Approved"),
        ("published", "Published"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name="deliverables")
    title = models.CharField(max_length=200)
    deliverable_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="reel")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="planned")
    revision_count = models.PositiveIntegerField(default=0)
    due_date = models.DateField(null=True, blank=True)
    published_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
