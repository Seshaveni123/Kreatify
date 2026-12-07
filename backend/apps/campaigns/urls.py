from django.urls import path
from apps.campaigns.views import CampaignListCreateView, DeliverableCreateUpdateView

urlpatterns = [
    path("", CampaignListCreateView.as_view(), name="campaigns-list-create"),
    path("<uuid:campaign_id>/deliverables/", DeliverableCreateUpdateView.as_view(), name="deliverables-create"),
    path("<uuid:campaign_id>/deliverables/<uuid:deliverable_id>/", DeliverableCreateUpdateView.as_view(), name="deliverables-update"),
]
