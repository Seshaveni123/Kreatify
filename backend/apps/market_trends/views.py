from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.market_trends.models import CompetitorAccount, MarketTrend
from common.permissions import IsWorkspaceMember, IsWorkspaceWriteAllowed


DEFAULT_TRENDS = [
    ("Education", "AI Creator Workflows & Faceless B-Roll", "ai workflow", "rising", 92, 95, "Creators sharing repeatable production systems see higher saves."),
    ("Finance", "Tax-Saving & Section 44ADA Breakdowns", "44ada tax", "rising", 88, 93, "High search interest among Indian freelancers and creators."),
    ("Beauty", "Barrier-Repair Minimalist Routines", "barrier repair", "rising", 85, 89, "Shift away from 10-step routines toward dermatologist-backed basics."),
    ("Tech", "Desk Setup & Creator Audio Gear under ₹25k", "creator mic", "seasonal", 79, 84, "Strong Q3-Q4 purchase intent for budget studio upgrades."),
    ("Fashion", "Capsule Wardrobe & Re-wear Styling", "capsule wardrobe", "rising", 83, 87, "Sustainable outfit repeats outperforming fast-fashion hauls."),
    ("Fitness", "Zone 2 Cardio & Mobility Snacks", "zone 2", "rising", 77, 81, "Short 20-second mobility reels driving high share rates."),
    ("Food", "High-Protein 15-Minute Tiffin Recipes", "protein tiffin", "rising", 90, 91, "Strong save-to-view ratio among working professionals."),
    ("Travel", "Off-Season Slow Travel Guides", "slow travel", "seasonal", 74, 79, "Detailed itinerary carousels outperforming generic montages."),
    ("Lifestyle", "Over-edited Aesthetic Vlogs", "aesthetic vlog", "declining", 42, 45, "Audiences increasingly prefer raw, story-first hooks."),
]


def _ensure_trends():
    if MarketTrend.objects.exists():
        return
    MarketTrend.objects.bulk_create(
        [
            MarketTrend(
                industry=ind,
                topic=topic,
                keyword=kw,
                direction=direction,
                search_interest_score=si,
                relevance_score=rel,
                summary=summary,
            )
            for ind, topic, kw, direction, si, rel, summary in DEFAULT_TRENDS
        ]
    )


class CompetitorListCreateView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        competitors = CompetitorAccount.objects.filter(workspace=request.active_workspace).order_by("-created_at")
        return Response(
            {
                "results": [
                    {
                        "id": str(c.id),
                        "username": c.username,
                        "industry": c.industry,
                        "followers_count_observed": c.followers_count_observed,
                        "posting_frequency_per_week": float(c.posting_frequency_per_week),
                        "avg_engagement_estimated": float(c.avg_engagement_estimated),
                        "top_categories": c.top_categories,
                        "public_brand_collabs": c.public_brand_collabs,
                        "notes": c.notes,
                        "data_notice": "Followers & brand collabs reflect observed public profile data; engagement rate is an estimate.",
                    }
                    for c in competitors
                ]
            }
        )

    def post(self, request):
        username = (request.data.get("username") or "").strip().lstrip("@")
        if not username:
            return Response({"detail": "Competitor username is required."}, status=status.HTTP_400_BAD_REQUEST)
        comp, created = CompetitorAccount.objects.update_or_create(
            workspace=request.active_workspace,
            username=username,
            defaults={
                "industry": request.data.get("industry", "Lifestyle"),
                "followers_count_observed": int(request.data.get("followers_count_observed", 0)),
                "posting_frequency_per_week": float(request.data.get("posting_frequency_per_week", 3.5)),
                "avg_engagement_estimated": float(request.data.get("avg_engagement_estimated", 4.1)),
                "top_categories": request.data.get("top_categories", ["Education", "Behind the Scenes"]),
                "public_brand_collabs": request.data.get("public_brand_collabs", []),
                "notes": request.data.get("notes", ""),
            },
        )
        return Response(
            {"id": str(comp.id), "username": comp.username, "created": created},
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class CompetitorDetailView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def delete(self, request, competitor_id):
        deleted, _ = CompetitorAccount.objects.filter(id=competitor_id, workspace=request.active_workspace).delete()
        if not deleted:
            return Response({"detail": "Competitor not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MarketTrendListView(APIView):
    permission_classes = [IsWorkspaceMember]

    def get(self, request):
        _ensure_trends()
        industry = request.query_params.get("industry")
        direction = request.query_params.get("direction")
        qs = MarketTrend.objects.all()
        if industry and industry.lower() != "all":
            qs = qs.filter(industry__iexact=industry)
        if direction and direction.lower() != "all":
            qs = qs.filter(direction__iexact=direction)
        return Response(
            {
                "results": [
                    {
                        "id": str(t.id),
                        "industry": t.industry,
                        "topic": t.topic,
                        "keyword": t.keyword,
                        "direction": t.direction,
                        "search_interest_score": t.search_interest_score,
                        "relevance_score": t.relevance_score,
                        "source_adapter": t.source_adapter,
                        "summary": t.summary,
                        "updated_at": t.updated_at,
                    }
                    for t in qs
                ]
            }
        )
