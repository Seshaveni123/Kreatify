from django.urls import path
from apps.market_trends.views import (
    CompetitorDetailView,
    CompetitorListCreateView,
    MarketTrendListView,
)

urlpatterns = [
    path("competitors/", CompetitorListCreateView.as_view(), name="competitors-list-create"),
    path("competitors/<uuid:competitor_id>/", CompetitorDetailView.as_view(), name="competitor-detail"),
    path("trends/", MarketTrendListView.as_view(), name="market-trends-list"),
]
