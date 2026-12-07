from django.urls import path
from apps.brands.views import (
    BrandListCreateView,
    CollaborationDetailView,
    CollaborationListCreateView,
)

urlpatterns = [
    path("brands/", BrandListCreateView.as_view(), name="brands-list-create"),
    path("deals/", CollaborationListCreateView.as_view(), name="deals-list-create"),
    path("deals/<uuid:deal_id>/", CollaborationDetailView.as_view(), name="deal-detail"),
]
