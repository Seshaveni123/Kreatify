from django.urls import path
from apps.reports.views import ReportExportView

urlpatterns = [
    path("export/", ReportExportView.as_view(), name="reports-export"),
]
