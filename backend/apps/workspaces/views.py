from django.utils.text import slugify
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User, UserRole
from apps.workspaces.models import PricingPlan, Workspace, WorkspaceMembership
from common.permissions import IsWorkspaceMember


def _ensure_default_pricing_plans():
    if PricingPlan.objects.exists():
        return
    PricingPlan.objects.bulk_create(
        [
            PricingPlan(
                slug="free",
                name="Free",
                tagline="For solo creators getting organized.",
                monthly_price_inr=0,
                annual_price_inr=0,
                features=[
                    "1 Instagram account sync",
                    "Basic engagement & reel analytics",
                    "Up to 5 brand deals in CRM",
                    "Manual expense & revenue ledger",
                    "India tax regime estimator (preview)",
                ],
                is_highlighted=False,
                sort_order=1,
            ),
            PricingPlan(
                slug="creator-pro",
                name="Creator Pro",
                tagline="Full AI intelligence, invoicing & India tax suite.",
                monthly_price_inr=1499,
                annual_price_inr=14390,
                features=[
                    "Unlimited content intelligence & ML predictions",
                    "AI script, hook & caption studio",
                    "Unlimited brand CRM, contracts & deliverables",
                    "GST invoices, PDF exports & receipt OCR",
                    "Full India Tax Center (44ADA, Old vs New, TDS)",
                    "AI Creator Business Assistant (RAG)",
                ],
                is_highlighted=True,
                sort_order=2,
            ),
            PricingPlan(
                slug="business-agency",
                name="Business / Agency",
                tagline="Multi-creator workspaces & role-based permissions.",
                monthly_price_inr=4999,
                annual_price_inr=47990,
                features=[
                    "Multi-workspace agency management",
                    "Role-based access (Manager, Finance, Analyst)",
                    "Cross-creator profitability & payout tracking",
                    "Dedicated audit logs & CSV/Excel/PDF reports",
                    "Priority onboarding & configurable LLM/API keys",
                ],
                is_highlighted=False,
                sort_order=3,
            ),
        ]
    )


class PublicPricingPlanListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        _ensure_default_pricing_plans()
        plans = PricingPlan.objects.filter(is_active=True).order_by("sort_order")
        return Response(
            {
                "results": [
                    {
                        "id": str(p.id),
                        "slug": p.slug,
                        "name": p.name,
                        "tagline": p.tagline,
                        "monthly_price_inr": str(p.monthly_price_inr),
                        "annual_price_inr": str(p.annual_price_inr),
                        "features": p.features,
                        "is_highlighted": p.is_highlighted,
                    }
                    for p in plans
                ]
            }
        )


class WorkspaceListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        memberships = WorkspaceMembership.objects.select_related("workspace").filter(
            user=request.user, is_active=True
        )
        return Response(
            {
                "results": [
                    {
                        "id": str(m.workspace.id),
                        "name": m.workspace.name,
                        "slug": m.workspace.slug,
                        "workspace_type": m.workspace.workspace_type,
                        "currency": m.workspace.currency,
                        "industry": m.workspace.industry,
                        "role": m.role,
                    }
                    for m in memberships
                ]
            }
        )

    def post(self, request):
        name = (request.data.get("name") or "").strip()
        if not name:
            return Response({"detail": "Workspace name is required."}, status=status.HTTP_400_BAD_REQUEST)
        ws_type = request.data.get("workspace_type", "creator")
        industry = request.data.get("industry", "Lifestyle")
        currency = request.data.get("currency", "INR")
        slug = f"{slugify(name)[:40]}-{str(request.user.id)[:6]}-{Workspace.objects.count() + 1}"
        ws = Workspace.objects.create(
            name=name,
            slug=slug,
            workspace_type=ws_type,
            owner=request.user,
            industry=industry,
            currency=currency,
        )
        role = UserRole.AGENCY_OWNER if ws_type == "agency" else UserRole.CREATOR
        WorkspaceMembership.objects.create(workspace=ws, user=request.user, role=role)
        return Response(
            {
                "id": str(ws.id),
                "name": ws.name,
                "slug": ws.slug,
                "workspace_type": ws.workspace_type,
                "currency": ws.currency,
                "industry": ws.industry,
                "role": role,
            },
            status=status.HTTP_201_CREATED,
        )


class WorkspaceMembersView(APIView):
    permission_classes = [IsWorkspaceMember]

    def get(self, request):
        ws = request.active_workspace
        members = WorkspaceMembership.objects.select_related("user").filter(workspace=ws, is_active=True)
        return Response(
            {
                "results": [
                    {
                        "id": str(m.id),
                        "email": m.user.email,
                        "full_name": m.user.full_name,
                        "role": m.role,
                        "created_at": m.created_at,
                    }
                    for m in members
                ]
            }
        )

    def post(self, request):
        ws = request.active_workspace
        membership = request.active_membership
        if membership.role not in (UserRole.AGENCY_OWNER, UserRole.AGENCY_MANAGER, UserRole.CREATOR):
            return Response({"detail": "Only owners or managers can invite members."}, status=status.HTTP_403_FORBIDDEN)

        email = (request.data.get("email") or "").strip().lower()
        role = request.data.get("role", UserRole.TEAM_MEMBER)
        if role == UserRole.PLATFORM_ADMIN:
            return Response({"detail": "Cannot assign platform_admin role."}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.filter(email=email).first()
        if not user:
            return Response({"detail": "User with that email was not found."}, status=status.HTTP_404_NOT_FOUND)

        m, _ = WorkspaceMembership.objects.update_or_create(
            workspace=ws, user=user, defaults={"role": role, "is_active": True}
        )
        return Response(
            {"id": str(m.id), "email": user.email, "full_name": user.full_name, "role": m.role},
            status=status.HTTP_201_CREATED,
        )
