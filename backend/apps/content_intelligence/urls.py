from django.urls import path
from apps.content_intelligence.views import ContentIntelligenceView

urlpatterns = [
    path("", ContentIntelligenceView.as_view(), name="content-intelligence"),
]
