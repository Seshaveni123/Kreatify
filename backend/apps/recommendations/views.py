from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.market_trends.models import CompetitorAccount, MarketTrend
from apps.market_trends.views import _ensure_trends
from apps.recommendations.models import ContentRecommendation
from apps.social_media.models import SocialMediaPost
from common.permissions import IsWorkspaceWriteAllowed


class RecommendationListGenerateView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        recs = ContentRecommendation.objects.filter(workspace=request.active_workspace)[:20]
        return Response(
            {
                "results": [
                    {
                        "id": str(r.id),
                        "suggested_topic": r.suggested_topic,
                        "target_audience": r.target_audience,
                        "content_format": r.content_format,
                        "trend_evidence": r.trend_evidence,
                        "historical_evidence": r.historical_evidence,
                        "suggested_hook": r.suggested_hook,
                        "suggested_cta": r.suggested_cta,
                        "priority_score": r.priority_score,
                        "status": r.status,
                        "disclaimer": "Priority score reflects historical alignment and trend signals, not a guaranteed virality probability.",
                    }
                    for r in recs
                ]
            }
        )

    def post(self, request):
        _ensure_trends()
        ws = request.active_workspace
        posts = list(SocialMediaPost.objects.filter(workspace=ws).prefetch_related("metrics")[:15])
        competitors = list(CompetitorAccount.objects.filter(workspace=ws)[:5])
        trends = list(MarketTrend.objects.filter(direction="rising").order_by("-relevance_score")[:4])

        # Determine creator's strongest historical category
        cat_views = {}
        for p in posts:
            m = p.metrics.order_by("-snapshot_date").first()
            if m:
                cat_views.setdefault(p.category, []).append(m.views)
        top_cat = max(cat_views.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))[0] if cat_views else ws.industry
        avg_top_views = int(sum(cat_views[top_cat]) / len(cat_views[top_cat])) if cat_views and top_cat in cat_views else 0

        comp_note = (
            f"Competitor benchmark ({', '.join('@' + c.username for c in competitors)}) shows active demand in {', '.join(c.industry for c in competitors[:2])}."
            if competitors
            else "No competitors added yet; recommendations weighted toward workspace history and rising industry trends."
        )

        created = []
        for idx, trend in enumerate(trends[:3]):
            hist_ev = (
                f"Your {top_cat} posts averaged {avg_top_views:,} views. {comp_note}"
                if avg_top_views > 0
                else f"Workspace has limited historical posts; leaning on {ws.industry} industry signals. {comp_note}"
            )
            rec = ContentRecommendation.objects.create(
                workspace=ws,
                suggested_topic=f"{trend.topic}: Practical Creator Breakdown",
                target_audience=f"{ws.industry} followers & aspiring creators",
                content_format="REEL" if idx % 2 == 0 else "CAROUSEL_ALBUM",
                trend_evidence=f"Trend '{trend.keyword}' is {trend.direction} with search interest {trend.search_interest_score}/100 ({trend.source_adapter}).",
                historical_evidence=hist_ev,
                suggested_hook=f"Most creators get {trend.keyword} wrong — here is the 3-step fix.",
                suggested_cta="Save this post and comment 'GUIDE' for the checklist.",
                priority_score=min(96, max(65, trend.relevance_score - idx * 3)),
            )
            created.append(
                {
                    "id": str(rec.id),
                    "suggested_topic": rec.suggested_topic,
                    "target_audience": rec.target_audience,
                    "content_format": rec.content_format,
                    "trend_evidence": rec.trend_evidence,
                    "historical_evidence": rec.historical_evidence,
                    "suggested_hook": rec.suggested_hook,
                    "suggested_cta": rec.suggested_cta,
                    "priority_score": rec.priority_score,
                }
            )
        return Response({"created": created}, status=status.HTTP_201_CREATED)
