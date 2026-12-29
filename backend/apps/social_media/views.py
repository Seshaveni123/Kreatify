import secrets
from datetime import datetime, timedelta
from decimal import Decimal
from urllib.parse import urlencode
import httpx
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.social_media.models import (
    AudienceSnapshot,
    ConnectedSocialAccount,
    PostMetric,
    SocialMediaPost,
)
from common.encryption import decrypt_value, encrypt_value
from common.permissions import IsWorkspaceWriteAllowed


def _upsert_media_items(account: ConnectedSocialAccount, items: list[dict], today):
    """Persist fetched Instagram media items and daily engagement snapshots."""
    for item in items:
        ts = item.get("timestamp")
        pub_dt = datetime.fromisoformat(ts.replace("Z", "+00:00")) if ts else timezone.now()
        caption = item.get("caption") or ""
        tags = [w.lstrip("#") for w in caption.split() if w.startswith("#")][:10]
        mtype = item.get("media_type", "IMAGE")
        if mtype == "VIDEO":
            mtype = "REEL"
        post, _ = SocialMediaPost.objects.update_or_create(
            account=account,
            ig_media_id=item["id"],
            defaults={
                "workspace": account.workspace,
                "media_type": mtype,
                "caption": caption,
                "hashtags": tags,
                "permalink": item.get("permalink") or "",
                "thumbnail_url": item.get("thumbnail_url") or "",
                "published_at": pub_dt,
            },
        )
        likes = int(item.get("like_count", 0))
        comments = int(item.get("comments_count", 0))
        reach = max(account.followers_count, 1)
        eng = Decimal(str(round(((likes + comments) / reach) * 100, 2)))
        PostMetric.objects.update_or_create(
            post=post,
            snapshot_date=today,
            defaults={
                "views": likes * 12,
                "reach": reach,
                "likes": likes,
                "comments": comments,
                "engagement_rate": eng,
            },
        )


def _sync_live_instagram_direct(account: ConnectedSocialAccount, access_token: str):
    """Fetch Business/Creator profile and media directly from graph.instagram.com (Instagram Login)."""
    graph_base = "https://graph.instagram.com/v21.0"
    today = timezone.now().date()
    with httpx.Client(timeout=15.0) as client:
        prof_resp = client.get(
            f"{graph_base}/me",
            params={
                "fields": "user_id,username,name,account_type,followers_count,follows_count,media_count",
                "access_token": access_token,
            },
        )
        prof = prof_resp.json()
        if prof_resp.status_code != 200 or "username" not in prof:
            raise ValueError(prof.get("error", {}).get("message", "Failed to fetch Instagram profile."))

        account.ig_user_id = str(prof.get("user_id") or prof.get("id") or "")
        account.username = prof.get("username", account.username)
        account.full_name = prof.get("name", account.full_name)
        account.account_type = "INSTAGRAM_DIRECT"
        account.followers_count = int(prof.get("followers_count", 0))
        account.follows_count = int(prof.get("follows_count", 0))
        account.media_count = int(prof.get("media_count", 0))
        account.last_synced_at = timezone.now()
        account.save()

        AudienceSnapshot.objects.update_or_create(
            account=account,
            snapshot_date=today,
            defaults={"followers_count": account.followers_count, "follower_delta": 0, "reach_total": 0},
        )

        media_resp = client.get(
            f"{graph_base}/me/media",
            params={
                "fields": "id,caption,media_type,permalink,thumbnail_url,timestamp,like_count,comments_count",
                "limit": 25,
                "access_token": access_token,
            },
        )
        if media_resp.status_code == 200:
            _upsert_media_items(account, media_resp.json().get("data", []), today)


def _sync_live_instagram_graph(account: ConnectedSocialAccount, access_token: str):
    """Fetch Business/Creator profile and media posts from Meta's official Graph API."""
    graph_base = "https://graph.facebook.com/v20.0"
    today = timezone.now().date()
    with httpx.Client(timeout=15.0) as client:
        pages_resp = client.get(
            f"{graph_base}/me/accounts",
            params={"fields": "id,name,instagram_business_account", "access_token": access_token},
        )
        pages_data = pages_resp.json()
        if pages_resp.status_code != 200:
            raise ValueError(pages_data.get("error", {}).get("message", "Failed to query Meta Pages."))

        ig_id = None
        for page in pages_data.get("data", []):
            ig_obj = page.get("instagram_business_account")
            if ig_obj and ig_obj.get("id"):
                ig_id = ig_obj["id"]
                break

        if not ig_id:
            raise ValueError(
                "No Instagram Business or Creator account found linked to your Facebook Page. "
                "Only Public Business/Creator accounts can connect via Meta OAuth."
            )

        prof_resp = client.get(
            f"{graph_base}/{ig_id}",
            params={"fields": "id,username,name,followers_count,follows_count,media_count", "access_token": access_token},
        )
        prof = prof_resp.json()
        if prof_resp.status_code != 200:
            raise ValueError(prof.get("error", {}).get("message", "Failed to fetch Instagram profile."))

        account.ig_user_id = prof.get("id", ig_id)
        account.username = prof.get("username", account.username)
        account.full_name = prof.get("name", account.full_name)
        account.account_type = "BUSINESS_OR_CREATOR"
        account.followers_count = int(prof.get("followers_count", 0))
        account.follows_count = int(prof.get("follows_count", 0))
        account.media_count = int(prof.get("media_count", 0))
        account.last_synced_at = timezone.now()
        account.save()

        AudienceSnapshot.objects.update_or_create(
            account=account,
            snapshot_date=today,
            defaults={"followers_count": account.followers_count, "follower_delta": 0, "reach_total": 0},
        )

        media_resp = client.get(
            f"{graph_base}/{ig_id}/media",
            params={
                "fields": "id,caption,media_type,permalink,thumbnail_url,timestamp,like_count,comments_count",
                "limit": 25,
                "access_token": access_token,
            },
        )
        if media_resp.status_code == 200:
            _upsert_media_items(account, media_resp.json().get("data", []), today)


def _seed_demo_instagram_data(account: ConnectedSocialAccount):
    """Populate clearly labelled demo analytics records when Meta API credentials are not configured."""
    now = timezone.now()
    today = now.date()

    # 30-day audience growth history
    base_followers = 46200
    for i in range(30, -1, -1):
        d = today - timedelta(days=i)
        delta = 75 + (30 - i) * 4 + (15 if i % 5 == 0 else 0)
        base_followers += delta
        AudienceSnapshot.objects.update_or_create(
            account=account,
            snapshot_date=d,
            defaults={
                "followers_count": base_followers,
                "follower_delta": delta,
                "reach_total": 14000 + (30 - i) * 420,
            },
        )
    account.followers_count = base_followers
    account.follows_count = 412
    account.media_count = 8
    account.last_synced_at = now
    account.save(update_fields=["followers_count", "follows_count", "media_count", "last_synced_at"])

    sample_posts = [
        ("REEL", "How I batch 12 brand reels in 4 hours using one lighting setup", ["creatortips", "reelsstrategy", "workflow"], "Education", 34, "Stop filming one reel a day.", 142800, 118400, 9640, 412, 1890, 2410, 2),
        ("REEL", "3 clauses I never sign in an Indian brand contract", ["branddeals", "creatorbusiness", "indiacreators"], "Finance", 42, "Read clause 4 before you sign.", 198400, 162100, 14200, 680, 3420, 4890, 6),
        ("CAROUSEL_ALBUM", "My exact Q3 studio gear breakdown under ₹45,000", ["studiogear", "budgetsetup"], "Tech", 0, "You don't need a ₹2L camera.", 54200, 48900, 4120, 198, 540, 1650, 10),
        ("REEL", "Behind the scenes: shooting a skincare campaign at golden hour", ["skincare", "bts", "ugc"], "Beauty", 26, "Watch how natural light changes everything.", 88600, 74200, 6320, 240, 810, 1120, 14),
        ("IMAGE", "Why I turned down a ₹80k barter-only offer this week", ["creatorworth", "pricing"], "Finance", 0, "Your audience trust has a price.", 41500, 38100, 3890, 315, 420, 890, 19),
        ("REEL", "5 hook templates that doubled my 3-second retention", ["hookideas", "growth", "contenttips"], "Education", 29, "Your first 1.5 seconds decide everything.", 165300, 139000, 11850, 510, 2670, 3980, 23),
    ]

    for idx, (mtype, caption, tags, cat, dur, hook, views, reach, likes, comments, shares, saves, days_ago) in enumerate(sample_posts):
        post, _ = SocialMediaPost.objects.update_or_create(
            account=account,
            ig_media_id=f"demo_media_{account.id}_{idx}",
            defaults={
                "workspace": account.workspace,
                "media_type": mtype,
                "caption": caption,
                "hashtags": tags,
                "category": cat,
                "duration_seconds": dur,
                "hook_text": hook,
                "is_sponsored": idx in (3,),
                "published_at": now - timedelta(days=days_ago),
            },
        )
        eng_rate = Decimal(str(round(((likes + comments + shares + saves) / max(reach, 1)) * 100, 2)))
        PostMetric.objects.update_or_create(
            post=post,
            snapshot_date=today,
            defaults={
                "views": views,
                "reach": reach,
                "impressions": int(reach * 1.18),
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "saves": saves,
                "engagement_rate": eng_rate,
            },
        )


class InstagramOAuthStartView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        state = secrets.token_urlsafe(24)
        request.session["meta_oauth_state"] = state
        if not settings.META_APP_ID:
            return Response(
                {
                    "configured": False,
                    "demo_mode_available": True,
                    "state": state,
                    "message": "Meta App credentials (META_APP_ID / META_APP_SECRET) are not configured. You can connect a clearly labelled Demo Instagram Account to test all analytics workflows.",
                }
            )
        config_id = getattr(settings, "META_LOGIN_CONFIG_ID", "")
        provider = getattr(settings, "META_OAUTH_PROVIDER", "instagram")
        if config_id:
            params = urlencode(
                {
                    "client_id": settings.META_APP_ID,
                    "redirect_uri": settings.META_REDIRECT_URI,
                    "config_id": config_id,
                    "override_default_response_type": "true",
                    "response_type": "code",
                    "state": state,
                }
            )
            auth_url = f"https://www.facebook.com/v20.0/dialog/oauth?{params}"
        elif provider == "instagram":
            params = urlencode(
                {
                    "enable_fb_login": "0",
                    "force_authentication": "1",
                    "client_id": settings.META_APP_ID,
                    "redirect_uri": settings.META_REDIRECT_URI,
                    "response_type": "code",
                    "scope": getattr(
                        settings,
                        "META_OAUTH_SCOPES",
                        "instagram_business_basic,instagram_business_manage_insights",
                    ),
                    "state": state,
                }
            )
            auth_url = f"https://www.instagram.com/oauth/authorize?{params}"
        else:
            params = urlencode(
                {
                    "client_id": settings.META_APP_ID,
                    "redirect_uri": settings.META_REDIRECT_URI,
                    "scope": getattr(settings, "META_OAUTH_SCOPES", "public_profile"),
                    "response_type": "code",
                    "state": state,
                }
            )
            auth_url = f"https://www.facebook.com/v20.0/dialog/oauth?{params}"
        return Response(
            {
                "configured": True,
                "demo_mode_available": False,
                "authorization_url": auth_url,
                "state": state,
            }
        )


class SocialAccountListConnectView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        accounts = ConnectedSocialAccount.objects.filter(workspace=request.active_workspace, is_connected=True)
        return Response(
            {
                "results": [
                    {
                        "id": str(a.id),
                        "platform": a.platform,
                        "username": a.username,
                        "full_name": a.full_name,
                        "account_type": a.account_type,
                        "followers_count": a.followers_count,
                        "follows_count": a.follows_count,
                        "media_count": a.media_count,
                        "is_demo_mode": a.is_demo_mode,
                        "last_synced_at": a.last_synced_at,
                    }
                    for a in accounts
                ]
            }
        )

    @transaction.atomic
    def post(self, request):
        mode = request.data.get("mode", "demo")
        username = (request.data.get("username") or "creator.studio").strip().lstrip("@")
        if mode == "oauth":
            if not settings.META_APP_ID or not settings.META_APP_SECRET:
                return Response(
                    {"detail": "Meta OAuth is not configured on the server (META_APP_ID / META_APP_SECRET)."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            code = (request.data.get("code") or "").rstrip("#_")
            state = request.data.get("state", "")
            if not code or state != request.session.get("meta_oauth_state"):
                return Response({"detail": "Invalid OAuth state or code."}, status=status.HTTP_400_BAD_REQUEST)

            config_id = getattr(settings, "META_LOGIN_CONFIG_ID", "")
            provider = getattr(settings, "META_OAUTH_PROVIDER", "instagram")
            use_instagram_direct = provider == "instagram" and not config_id
            with httpx.Client(timeout=15.0) as client:
                if use_instagram_direct:
                    token_resp = client.post(
                        "https://api.instagram.com/oauth/access_token",
                        data={
                            "client_id": settings.META_APP_ID,
                            "client_secret": settings.META_APP_SECRET,
                            "grant_type": "authorization_code",
                            "redirect_uri": settings.META_REDIRECT_URI,
                            "code": code,
                        },
                    )
                    token_data = token_resp.json()
                    if token_resp.status_code != 200 or "access_token" not in token_data:
                        return Response(
                            {
                                "detail": token_data.get("error_message")
                                or token_data.get("error", {}).get("message")
                                or "Instagram OAuth token exchange failed."
                            },
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    access_token = token_data["access_token"]
                else:
                    token_resp = client.get(
                        "https://graph.facebook.com/v20.0/oauth/access_token",
                        params={
                            "client_id": settings.META_APP_ID,
                            "client_secret": settings.META_APP_SECRET,
                            "redirect_uri": settings.META_REDIRECT_URI,
                            "code": code,
                        },
                    )
                    token_data = token_resp.json()
                    if token_resp.status_code != 200 or "access_token" not in token_data:
                        return Response(
                            {"detail": token_data.get("error", {}).get("message", "Meta OAuth token exchange failed.")},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    access_token = token_data["access_token"]

            account, _ = ConnectedSocialAccount.objects.update_or_create(
                workspace=request.active_workspace,
                platform="instagram",
                username=username,
                defaults={
                    "full_name": request.data.get("full_name", username),
                    "access_token_encrypted": encrypt_value(access_token),
                    "is_demo_mode": False,
                    "is_connected": True,
                    "last_synced_at": timezone.now(),
                },
            )
            try:
                if use_instagram_direct:
                    _sync_live_instagram_direct(account, access_token)
                else:
                    _sync_live_instagram_graph(account, access_token)
            except ValueError as exc:
                return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
            return Response(
                {
                    "id": str(account.id),
                    "username": account.username,
                    "followers_count": account.followers_count,
                    "is_demo_mode": False,
                },
                status=status.HTTP_201_CREATED,
            )

        # Clearly labelled Demo Mode
        account, _ = ConnectedSocialAccount.objects.update_or_create(
            workspace=request.active_workspace,
            platform="instagram",
            username=username,
            defaults={
                "full_name": request.data.get("full_name", "Demo Creator Studio"),
                "account_type": "CREATOR",
                "is_demo_mode": True,
                "is_connected": True,
            },
        )
        _seed_demo_instagram_data(account)
        return Response(
            {
                "id": str(account.id),
                "username": account.username,
                "followers_count": account.followers_count,
                "is_demo_mode": True,
                "label": "DEMO DATA — Not live Instagram API data",
            },
            status=status.HTTP_201_CREATED,
        )


class SocialAccountSyncView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def post(self, request, account_id):
        account = ConnectedSocialAccount.objects.filter(
            id=account_id, workspace=request.active_workspace
        ).first()
        if not account:
            return Response({"detail": "Social account not found."}, status=status.HTTP_404_NOT_FOUND)
        if account.is_demo_mode:
            _seed_demo_instagram_data(account)
            return Response({"detail": "Demo Instagram metrics refreshed.", "is_demo_mode": True})
        token = decrypt_value(account.access_token_encrypted)
        if not token:
            return Response({"detail": "No stored OAuth token found. Please reconnect."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            if account.account_type == "INSTAGRAM_DIRECT" or getattr(settings, "META_OAUTH_PROVIDER", "instagram") == "instagram":
                _sync_live_instagram_direct(account, token)
            else:
                _sync_live_instagram_graph(account, token)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"detail": "Synced live Instagram Business/Creator metrics.", "is_demo_mode": False})
