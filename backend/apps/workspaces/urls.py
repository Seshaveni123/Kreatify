from django.urls import path
from apps.workspaces.views import (
    PublicPricingPlanListView,
    WorkspaceListCreateView,
    WorkspaceMembersView,
)

urlpatterns = [
    path("pricing-plans/", PublicPricingPlanListView.as_view(), name="public-pricing-plans"),
    path("workspaces/", WorkspaceListCreateView.as_view(), name="workspaces-list-create"),
    path("workspaces/members/", WorkspaceMembersView.as_view(), name="workspaces-members"),
]
