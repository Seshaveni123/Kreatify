import uuid
from django.db import models
from apps.workspaces.models import Workspace


class ContentDraft(models.Model):
    FORMAT_CHOICES = [
        ("REEL", "Reel Script"),
        ("CAROUSEL", "Carousel Outline"),
        ("STORY", "Story Sequence"),
        ("CAPTION", "Caption & Hashtags"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="content_drafts")
    topic = models.CharField(max_length=200)
    content_format = models.CharField(max_length=20, choices=FORMAT_CHOICES, default="REEL")
    tone = models.CharField(max_length=60, default="Conversational & Authoritative")
    brand_voice = models.CharField(max_length=120, blank=True)
    hooks = models.JSONField(default=list)
    script_body = models.TextField()
    caption = models.TextField()
    hashtags = models.JSONField(default=list)
    cta = models.CharField(max_length=200, blank=True)
    provider_used = models.CharField(max_length=40, default="template_studio")
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
