import uuid
from django.db import models
from apps.workspaces.models import Workspace


class ConnectedSocialAccount(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="social_accounts")
    platform = models.CharField(max_length=30, default="instagram")
    ig_user_id = models.CharField(max_length=120, blank=True)
    username = models.CharField(max_length=120)
    full_name = models.CharField(max_length=150, blank=True)
    account_type = models.CharField(max_length=40, default="CREATOR")
    followers_count = models.PositiveIntegerField(default=0)
    follows_count = models.PositiveIntegerField(default=0)
    media_count = models.PositiveIntegerField(default=0)
    access_token_encrypted = models.TextField(blank=True)
    token_expires_at = models.DateTimeField(null=True, blank=True)
    is_demo_mode = models.BooleanField(default=False)
    is_connected = models.BooleanField(default=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("workspace", "platform", "username")


class SocialMediaPost(models.Model):
    MEDIA_TYPES = [
        ("REEL", "Instagram Reel"),
        ("IMAGE", "Instagram Post"),
        ("CAROUSEL_ALBUM", "Carousel"),
        ("STORY", "Story"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="social_posts")
    account = models.ForeignKey(ConnectedSocialAccount, on_delete=models.CASCADE, related_name="posts")
    ig_media_id = models.CharField(max_length=120, blank=True, db_index=True)
    media_type = models.CharField(max_length=30, choices=MEDIA_TYPES, default="REEL")
    caption = models.TextField(blank=True)
    hashtags = models.JSONField(default=list, blank=True)
    category = models.CharField(max_length=60, default="Education")
    duration_seconds = models.PositiveIntegerField(default=0)
    hook_text = models.CharField(max_length=255, blank=True)
    permalink = models.URLField(blank=True)
    thumbnail_url = models.URLField(blank=True)
    is_sponsored = models.BooleanField(default=False)
    published_at = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at"]


class PostMetric(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    post = models.ForeignKey(SocialMediaPost, on_delete=models.CASCADE, related_name="metrics")
    snapshot_date = models.DateField(db_index=True)
    views = models.PositiveIntegerField(default=0)
    reach = models.PositiveIntegerField(default=0)
    impressions = models.PositiveIntegerField(default=0)
    likes = models.PositiveIntegerField(default=0)
    comments = models.PositiveIntegerField(default=0)
    shares = models.PositiveIntegerField(default=0)
    saves = models.PositiveIntegerField(default=0)
    engagement_rate = models.DecimalField(max_digits=6, decimal_places=2, default=0)

    class Meta:
        ordering = ["-snapshot_date"]
        unique_together = ("post", "snapshot_date")


class AudienceSnapshot(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    account = models.ForeignKey(ConnectedSocialAccount, on_delete=models.CASCADE, related_name="audience_snapshots")
    snapshot_date = models.DateField(db_index=True)
    followers_count = models.PositiveIntegerField(default=0)
    follower_delta = models.IntegerField(default=0)
    reach_total = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["snapshot_date"]
        unique_together = ("account", "snapshot_date")
