from decimal import Decimal
from django.db.models import Sum
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.brands.models import Brand
from apps.campaigns.models import Campaign, Deliverable
from common.permissions import IsWorkspaceWriteAllowed


def _campaign_financials(campaign: Campaign):
    rev_sum = campaign.revenues.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
    # If no revenue record logged yet, fall back to campaign budget only for projected vs actual clarity
    exp_sum = campaign.expenses.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
    profit = rev_sum - exp_sum
    margin = round((profit / rev_sum) * Decimal("100"), 2) if rev_sum > 0 else Decimal("0.00")
    return {
        "campaign_revenue": float(rev_sum),
        "campaign_expenses": float(exp_sum),
        "campaign_profit": float(profit),
        "profit_margin_pct": float(margin),
    }


class CampaignListCreateView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def get(self, request):
        campaigns = (
            Campaign.objects.select_related("brand")
            .prefetch_related("deliverables", "revenues", "expenses")
            .filter(workspace=request.active_workspace)
        )
        results = []
        for c in campaigns:
            fin = _campaign_financials(c)
            results.append(
                {
                    "id": str(c.id),
                    "name": c.name,
                    "brand_id": str(c.brand_id),
                    "brand_name": c.brand.name,
                    "budget": float(c.budget),
                    "start_date": c.start_date.isoformat() if c.start_date else None,
                    "end_date": c.end_date.isoformat() if c.end_date else None,
                    "status": c.status,
                    "goal_views": c.goal_views,
                    "actual_views": c.actual_views,
                    "actual_reach": c.actual_reach,
                    "actual_engagement": c.actual_engagement,
                    "deliverables": [
                        {
                            "id": str(d.id),
                            "title": d.title,
                            "deliverable_type": d.deliverable_type,
                            "status": d.status,
                            "revision_count": d.revision_count,
                            "due_date": d.due_date.isoformat() if d.due_date else None,
                        }
                        for d in c.deliverables.all()
                    ],
                    **fin,
                }
            )
        return Response({"results": results})

    def post(self, request):
        name = (request.data.get("name") or "").strip()
        brand_id = request.data.get("brand_id")
        brand_name = (request.data.get("brand_name") or "").strip()
        if brand_id:
            brand = Brand.objects.filter(id=brand_id, workspace=request.active_workspace).first()
        elif brand_name:
            brand, _ = Brand.objects.get_or_create(workspace=request.active_workspace, name=brand_name)
        else:
            brand = None

        if not name or not brand:
            return Response({"detail": "Campaign name and brand are required."}, status=status.HTTP_400_BAD_REQUEST)

        campaign = Campaign.objects.create(
            workspace=request.active_workspace,
            brand=brand,
            name=name,
            budget=Decimal(str(request.data.get("budget", 0))),
            start_date=request.data.get("start_date") or None,
            end_date=request.data.get("end_date") or None,
            status=request.data.get("status", "active"),
            goal_views=int(request.data.get("goal_views", 50000)),
        )
        return Response(
            {"id": str(campaign.id), "name": campaign.name, "brand_name": brand.name, "status": campaign.status},
            status=status.HTTP_201_CREATED,
        )


class DeliverableCreateUpdateView(APIView):
    permission_classes = [IsWorkspaceWriteAllowed]

    def post(self, request, campaign_id):
        campaign = Campaign.objects.filter(id=campaign_id, workspace=request.active_workspace).first()
        if not campaign:
            return Response({"detail": "Campaign not found."}, status=status.HTTP_404_NOT_FOUND)
        title = (request.data.get("title") or "").strip()
        if not title:
            return Response({"detail": "Deliverable title is required."}, status=status.HTTP_400_BAD_REQUEST)
        d = Deliverable.objects.create(
            campaign=campaign,
            title=title,
            deliverable_type=request.data.get("deliverable_type", "reel"),
            status=request.data.get("status", "planned"),
            due_date=request.data.get("due_date") or None,
        )
        return Response({"id": str(d.id), "title": d.title, "status": d.status}, status=status.HTTP_201_CREATED)

    def patch(self, request, campaign_id, deliverable_id):
        d = Deliverable.objects.filter(
            id=deliverable_id, campaign_id=campaign_id, campaign__workspace=request.active_workspace
        ).first()
        if not d:
            return Response({"detail": "Deliverable not found."}, status=status.HTTP_404_NOT_FOUND)
        for field in ("title", "deliverable_type", "status", "revision_count", "due_date", "published_url"):
            if field in request.data:
                setattr(d, field, request.data[field])
        d.save()
        return Response({"id": str(d.id), "status": d.status, "revision_count": d.revision_count})
