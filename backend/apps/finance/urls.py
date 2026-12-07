from django.urls import path
from apps.finance.views import (
    ExpenseDetailView,
    ExpenseListCreateView,
    ProfitLossSummaryView,
    ReceiptOCRUploadView,
    RevenueListCreateView,
)

urlpatterns = [
    path("expenses/", ExpenseListCreateView.as_view(), name="expenses-list-create"),
    path("expenses/<uuid:expense_id>/", ExpenseDetailView.as_view(), name="expense-detail"),
    path("expenses/ocr-upload/", ReceiptOCRUploadView.as_view(), name="expense-ocr-upload"),
    path("revenue/", RevenueListCreateView.as_view(), name="revenue-list-create"),
    path("profit-loss/", ProfitLossSummaryView.as_view(), name="profit-loss-summary"),
]
