from statistics import median
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.social_media.models import ConnectedSocialAccount, PostMetric, SocialMediaPost
from common.permissions import IsWorkspaceMember, IsWorkspaceWriteAllowed


class ContentIntelligenceView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        posts = list(
            SocialMediaPost.objects.filter(workspace=request.active_workspace)
            .prefetch_related("metrics")
            .order_by("-published_at")
        )
        items = []
        for p in posts:
            m = p.metrics.order_by("-snapshot_date").first()
            if not m:
                continue
            items.append(
                {
                    "id": str(p.id),
                    "media_type": p.media_type,
                    "caption": p.caption,
                    "hashtags": p.hashtags,
                    "category": p.category,
                    "duration_seconds": p.duration_seconds,
                    "hook_text": p.hook_text or (p.caption[:60] + "..." if len(p.caption) > 60 else p.caption),
                    "views": m.views,
                    "reach": m.reach,
                    "likes": m.likes,
                    "comments": m.comments,
                    "shares": m.shares,
                    "saves": m.saves,
                    "engagement_rate": float(m.engagement_rate),
                    "published_at": p.published_at,
                }
            )

        if not items:
            return Response(
                {
                    "items": [],
                    "high_performers": [],
                    "low_performers": [],
                    "duration_buckets": [],
                    "hashtag_stats": [],
                    "content_gaps": [],
                    "median_views": 0,
                }
            )

        med_views = median([i["views"] for i in items])
        med_eng = median([i["engagement_rate"] for i in items])

        for i in items:
            if i["views"] >= med_views and i["engagement_rate"] >= med_eng:
                i["tier"] = "high"
                i["explanation"] = f"Outperformed workspace median ({int(med_views):,} views) with strong saves/shares."
            elif i["views"] < med_views * 0.7:
                i["tier"] = "low"
                i["explanation"] = "Below median reach; test a stronger opening hook or shorter pacing."
            else:
                i["tier"] = "average"
                i["explanation"] = "Consistent baseline performance."

        # Duration analysis for Reels
        buckets = {"<25s": [], "25-40s": [], "40s+": []}
        for i in items:
            if i["media_type"] != "REEL":
                continue
            d = i["duration_seconds"]
            if d < 25:
                buckets["<25s"].append(i["views"])
            elif d <= 40:
                buckets["25-40s"].append(i["views"])
            else:
                buckets["40s+"].append(i["views"])
        duration_buckets = [
            {"bucket": k, "count": len(v), "avg_views": round(sum(v) / len(v)) if v else 0}
            for k, v in buckets.items()
        ]

        # Hashtag aggregation
        tag_map = {}
        for i in items:
            for t in i["hashtags"]:
                entry = tag_map.setdefault(t, {"tag": f"#{t}", "uses": 0, "total_views": 0})
                entry["uses"] += 1
                entry["total_views"] += i["views"]
        hashtag_stats = sorted(
            [
                {"tag": v["tag"], "uses": v["uses"], "avg_views": round(v["total_views"] / v["uses"])}
                for v in tag_map.values()
            ],
            key=lambda x: x["avg_views"],
            reverse=True,
        )[:10]

        # Content gaps: high engagement categories with <= 2 posts
        cat_map = {}
        for i in items:
            c = cat_map.setdefault(i["category"], {"category": i["category"], "count": 0, "eng_sum": 0.0})
            c["count"] += 1
            c["eng_sum"] += i["engagement_rate"]
        content_gaps = [
            {
                "category": c["category"],
                "post_count": c["count"],
                "avg_engagement": round(c["eng_sum"] / c["count"], 2),
                "recommendation": f"High engagement ({round(c['eng_sum'] / c['count'], 2)}%) with only {c['count']} post(s) — increase cadence.",
            }
            for c in cat_map.values()
            if c["count"] <= 2 and (c["eng_sum"] / c["count"]) >= med_eng
        ]

        return Response(
            {
                "items": sorted(items, key=lambda x: x["views"], reverse=True),
                "high_performers": [i for i in items if i["tier"] == "high"],
                "low_performers": [i for i in items if i["tier"] == "low"],
                "duration_buckets": duration_buckets,
                "hashtag_stats": hashtag_stats,
                "content_gaps": content_gaps,
                "median_views": int(med_views),
            }
        )

    def post(self, request):
        """Allow creators to upload/log custom video or content export metrics for analysis."""
        account = ConnectedSocialAccount.objects.filter(workspace=request.active_workspace).first()
        if not account:
            account = ConnectedSocialAccount.objects.create(
                workspace=request.active_workspace,
                username="manual.uploads",
                full_name="Manual Content Uploads",
                is_demo_mode=False,
            )
        caption = request.data.get("caption", "")
        if not caption:
            return Response({"detail": "Caption or title is required."}, status=status.HTTP_400_BAD_REQUEST)

        post = SocialMediaPost.objects.create(
            workspace=request.active_workspace,
            account=account,
            media_type=request.data.get("media_type", "REEL"),
            caption=caption,
            hashtags=request.data.get("hashtags", []),
            category=request.data.get("category", "Education"),
            duration_seconds=int(request.data.get("duration_seconds", 30)),
            hook_text=request.data.get("hook_text", ""),
            published_at=timezone.now(),
        )
        views = int(request.data.get("views", 0))
        reach = max(int(request.data.get("reach", views)), 1)
        likes = int(request.data.get("likes", 0))
        comments = int(request.data.get("comments", 0))
        shares = int(request.data.get("shares", 0))
        saves = int(request.data.get("saves", 0))
        eng = round(((likes + comments + shares + saves) / reach) * 100, 2)
        PostMetric.objects.create(
            post=post,
            snapshot_date=timezone.now().date(),
            views=views,
            reach=reach,
            likes=likes,
            comments=comments,
            shares=shares,
            saves=saves,
            engagement_rate=eng,
        )
        return Response({"id": str(post.id), "engagement_rate": eng}, status=status.HTTP_201_CREATED)
