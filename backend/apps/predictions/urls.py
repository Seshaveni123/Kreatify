from django.urls import path
from apps.predictions.views import PerformancePredictionView

urlpatterns = [
    path("", PerformancePredictionView.as_view(), name="predictions"),
]
