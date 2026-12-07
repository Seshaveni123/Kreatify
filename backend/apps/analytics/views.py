from datetime import timedelta
from django.db.models import Avg, Sum
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.social_media.models import AudienceSnapshot, ConnectedSocialAccount, PostMetric, SocialMediaPost
from common.permissions import IsWorkspaceMember


class SocialAnalyticsOverviewView(APIView):
    permission_classes = [IsWorkspaceMember]

    def get(self, request):
        days_param = request.query_params.get("days", "30")
        try:
            days = max(1, min(int(days_param), 365))
        except ValueError:
            days = 30

        since_date = timezone.now().date() - timedelta(days=days)
        since_dt = timezone.now() - timedelta(days=days)

        accounts = ConnectedSocialAccount.objects.filter(workspace=request.active_workspace, is_connected=True)
        account = accounts.first()
        is_demo = bool(account and account.is_demo_mode)

        posts = SocialMediaPost.objects.filter(
            workspace=request.active_workspace, published_at__gte=since_dt
        ).prefetch_related("metrics")

        total_views = 0
        total_reach = 0
        total_likes = 0
        total_comments = 0
        total_shares = 0
        total_saves = 0
        eng_rates = []
        category_agg = {}
        post_rows = []

        for p in posts:
            m = p.metrics.order_by("-snapshot_date").first()
            if not m:
                continue
            total_views += m.views
            total_reach += m.reach
            total_likes += m.likes
            total_comments += m.comments
            total_shares += m.shares
            total_saves += m.saves
            eng_rates.append(float(m.engagement_rate))

            cat = category_agg.setdefault(p.category, {"category": p.category, "posts": 0, "views": 0, "avg_engagement": 0.0, "_sum_eng": 0.0})
            cat["posts"] += 1
            cat["views"] += m.views
            cat["_sum_eng"] += float(m.engagement_rate)

            post_rows.append(
                {
                    "id": str(p.id),
                    "media_type": p.media_type,
                    "caption": p.caption,
                    "category": p.category,
                    "duration_seconds": p.duration_seconds,
                    "published_at": p.published_at,
                    "views": m.views,
                    "reach": m.reach,
                    "likes": m.likes,
                    "comments": m.comments,
                    "shares": m.shares,
                    "saves": m.saves,
                    "engagement_rate": float(m.engagement_rate),
                }
            )

        categories = []
        for c in category_agg.values():
            c["avg_engagement"] = round(c["_sum_eng"] / max(c["posts"], 1), 2)
            del c["_sum_eng"]
            categories.append(c)

        growth_series = []
        if account:
            snaps = AudienceSnapshot.objects.filter(account=account, snapshot_date__gte=since_date).order_by("snapshot_date")
            growth_series = [
                {
                    "date": s.snapshot_date.isoformat(),
                    "followers": s.followers_count,
                    "delta": s.follower_delta,
                    "reach": s.reach_total,
                }
                for s in snaps
            ]

        avg_eng = round(sum(eng_rates) / len(eng_rates), 2) if eng_rates else 0.0

        return Response(
            {
                "has_account": account is not None,
                "is_demo_mode": is_demo,
                "account": {
                    "id": str(account.id),
                    "username": account.username,
                    "followers_count": account.followers_count,
                    "is_demo_mode": account.is_demo_mode,
                }
                if account
                else None,
                "summary": {
                    "followers": account.followers_count if account else 0,
                    "total_views": total_views,
                    "total_reach": total_reach,
                    "total_likes": total_likes,
                    "total_comments": total_comments,
                    "total_shares": total_shares,
                    "total_saves": total_saves,
                    "avg_engagement_rate": avg_eng,
                    "post_count": len(post_rows),
                },
                "growth_series": growth_series,
                "category_performance": categories,
                "top_posts": sorted(post_rows, key=lambda x: x["views"], reverse=True)[:10],
            }
        )
