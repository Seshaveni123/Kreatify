from django.urls import path
from apps.analytics.views import SocialAnalyticsOverviewView

urlpatterns = [
    path("overview/", SocialAnalyticsOverviewView.as_view(), name="analytics-overview"),
]
