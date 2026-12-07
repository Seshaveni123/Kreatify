from django.urls import path
from apps.recommendations.views import RecommendationListGenerateView

urlpatterns = [
    path("", RecommendationListGenerateView.as_view(), name="recommendations"),
]
