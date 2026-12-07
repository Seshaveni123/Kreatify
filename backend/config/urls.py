from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


def health_check(_request):
    return JsonResponse({"status": "ok", "service": "musepilot-backend"})


class OpenAPISchemaView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "openapi": "3.0.3",
                "info": {
                    "title": "MusePilot Creator Business OS API",
                    "version": "1.0.0",
                    "description": "Versioned REST API for MusePilot Web & Mobile applications.",
                },
                "paths": {
                    "/api/v1/auth/register/": {"post": {"summary": "Register user & workspace"}},
                    "/api/v1/auth/login/": {"post": {"summary": "JWT login"}},
                    "/api/v1/auth/refresh/": {"post": {"summary": "Rotate refresh token"}},
                    "/api/v1/analytics/overview/": {"get": {"summary": "Social analytics overview"}},
                    "/api/v1/content-intelligence/": {"get": {"summary": "Content performance intelligence"}},
                    "/api/v1/market/competitors/": {"get": {"summary": "Competitor intelligence"}},
                    "/api/v1/market/trends/": {"get": {"summary": "Market trend discovery"}},
                    "/api/v1/recommendations/": {"get": {"summary": "Explainable AI recommendations"}},
                    "/api/v1/predictions/": {"post": {"summary": "ML performance prediction"}},
                    "/api/v1/generator/": {"post": {"summary": "AI script & caption generator"}},
                    "/api/v1/calendar/": {"get": {"summary": "Content calendar"}},
                    "/api/v1/crm/deals/": {"get": {"summary": "Brand collaboration CRM"}},
                    "/api/v1/campaigns/": {"get": {"summary": "Campaign management & profitability"}},
                    "/api/v1/finance/expenses/": {"get": {"summary": "Expense ledger"}},
                    "/api/v1/finance/revenue/": {"get": {"summary": "Revenue ledger"}},
                    "/api/v1/finance/profit-loss/": {"get": {"summary": "Profit & loss + cash flow"}},
                    "/api/v1/invoices/": {"get": {"summary": "Invoice management"}},
                    "/api/v1/tax/estimate/": {"get": {"summary": "Deterministic India tax & GST engine"}},
                    "/api/v1/assistant/chat/": {"post": {"summary": "RAG AI creator business assistant"}},
                    "/api/v1/reports/export/": {"get": {"summary": "PDF/Excel/CSV report export"}},
                },
            }
        )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check),
    path("", include("django_prometheus.urls")),
    path("api/schema/", OpenAPISchemaView.as_view(), name="openapi-schema"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.workspaces.urls")),
    path("api/v1/social/", include("apps.social_media.urls")),
    path("api/v1/analytics/", include("apps.analytics.urls")),
    path("api/v1/content-intelligence/", include("apps.content_intelligence.urls")),
    path("api/v1/market/", include("apps.market_trends.urls")),
    path("api/v1/recommendations/", include("apps.recommendations.urls")),
    path("api/v1/predictions/", include("apps.predictions.urls")),
    path("api/v1/generator/", include("apps.content_generator.urls")),
    path("api/v1/calendar/", include("apps.calendar.urls")),
    path("api/v1/crm/", include("apps.brands.urls")),
    path("api/v1/campaigns/", include("apps.campaigns.urls")),
    path("api/v1/finance/", include("apps.finance.urls")),
    path("api/v1/invoices/", include("apps.invoices.urls")),
    path("api/v1/tax/", include("apps.tax.urls")),
    path("api/v1/assistant/", include("apps.ai_assistant.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/reports/", include("apps.reports.urls")),
]
