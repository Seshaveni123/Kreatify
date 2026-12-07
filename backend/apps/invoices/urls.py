from django.urls import path
from apps.invoices.views import (
    InvoiceListCreateView,
    InvoicePDFView,
    InvoiceRecordPaymentView,
)

urlpatterns = [
    path("", InvoiceListCreateView.as_view(), name="invoices-list-create"),
    path("<uuid:invoice_id>/pay/", InvoiceRecordPaymentView.as_view(), name="invoice-record-payment"),
    path("<uuid:invoice_id>/pdf/", InvoicePDFView.as_view(), name="invoice-pdf"),
]
