from django.urls import path
from apps.tax.views import TaxSummaryEstimateView

urlpatterns = [
    path("estimate/", TaxSummaryEstimateView.as_view(), name="tax-estimate"),
]
