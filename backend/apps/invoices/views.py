import io
from datetime import timedelta
from decimal import Decimal
from django.db import transaction
from django.http import HttpResponse
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import record_audit_event
from apps.brands.models import Brand
from apps.campaigns.models import Campaign
from apps.finance.models import RevenueRecord
from apps.invoices.models import Invoice, InvoiceItem, Payment
from common.permissions import IsFinanceAuthorized


def _serialize_invoice(inv: Invoice):
    return {
        "id": str(inv.id),
        "invoice_number": inv.invoice_number,
        "client_name": inv.client_name,
        "client_email": inv.client_email,
        "client_gstin": inv.client_gstin,
        "creator_gstin": inv.creator_gstin,
        "issue_date": inv.issue_date.isoformat(),
        "due_date": inv.due_date.isoformat(),
        "payment_terms": inv.payment_terms,
        "currency": inv.currency,
        "gst_rate": float(inv.gst_rate),
        "tds_rate": float(inv.tds_rate),
        "subtotal": float(inv.subtotal),
        "gst_amount": float(inv.gst_amount),
        "tds_expected": float(inv.tds_expected),
        "total_amount": float(inv.total_amount),
        "amount_paid": float(inv.amount_paid),
        "balance_due": float(max(Decimal("0.00"), inv.total_amount - inv.amount_paid - inv.tds_expected)),
        "status": inv.status,
        "items": [
            {
                "id": str(it.id),
                "description": it.description,
                "quantity": float(it.quantity),
                "unit_price": float(it.unit_price),
                "line_total": float(it.line_total),
            }
            for it in inv.items.all()
        ],
    }


class InvoiceListCreateView(APIView):
    permission_classes = [IsFinanceAuthorized]

    def get(self, request):
        invoices = Invoice.objects.prefetch_related("items").filter(workspace=request.active_workspace)
        return Response({"results": [_serialize_invoice(inv) for inv in invoices]})

    @transaction.atomic
    def post(self, request):
        client_name = (request.data.get("client_name") or "").strip()
        items_data = request.data.get("items") or []
        if not client_name or not items_data:
            return Response({"detail": "client_name and at least one line item are required."}, status=400)

        today = timezone.now().date()
        count = Invoice.objects.filter(workspace=request.active_workspace).count() + 1
        inv_number = request.data.get("invoice_number") or f"MP-{today.year}-{count:04d}"

        gst_rate = Decimal(str(request.data.get("gst_rate", "18.00")))
        tds_rate = Decimal(str(request.data.get("tds_rate", "10.00")))

        subtotal = Decimal("0.00")
        parsed_items = []
        for row in items_data:
            qty = Decimal(str(row.get("quantity", 1)))
            price = Decimal(str(row.get("unit_price", 0)))
            line_total = (qty * price).quantize(Decimal("0.01"))
            subtotal += line_total
            parsed_items.append((row.get("description", "Creator Deliverable"), qty, price, line_total))

        gst_amount = (subtotal * gst_rate / Decimal("100")).quantize(Decimal("0.01"))
        tds_expected = (subtotal * tds_rate / Decimal("100")).quantize(Decimal("0.01"))
        total_amount = subtotal + gst_amount

        brand = Brand.objects.filter(id=request.data.get("brand_id"), workspace=request.active_workspace).first() if request.data.get("brand_id") else None
        campaign = Campaign.objects.filter(id=request.data.get("campaign_id"), workspace=request.active_workspace).first() if request.data.get("campaign_id") else None

        inv = Invoice.objects.create(
            workspace=request.active_workspace,
            brand=brand,
            campaign=campaign,
            invoice_number=inv_number,
            client_name=client_name,
            client_email=request.data.get("client_email", ""),
            client_gstin=request.data.get("client_gstin", ""),
            creator_gstin=request.data.get("creator_gstin", ""),
            issue_date=request.data.get("issue_date") or today,
            due_date=request.data.get("due_date") or (today + timedelta(days=15)),
            payment_terms=request.data.get("payment_terms", "Net 15 Days"),
            currency=request.active_workspace.currency,
            gst_rate=gst_rate,
            tds_rate=tds_rate,
            subtotal=subtotal,
            gst_amount=gst_amount,
            tds_expected=tds_expected,
            total_amount=total_amount,
            status=request.data.get("status", "sent"),
            notes=request.data.get("notes", ""),
        )
        for desc, qty, price, line_total in parsed_items:
            InvoiceItem.objects.create(
                invoice=inv, description=desc, quantity=qty, unit_price=price, line_total=line_total
            )

        # Create a single linked RevenueRecord (accrued) so payments never double-count income
        RevenueRecord.objects.create(
            workspace=request.active_workspace,
            brand=brand,
            campaign=campaign,
            source="brand_deal",
            description=f"Invoice {inv.invoice_number} — {client_name}",
            amount=subtotal,
            amount_received=Decimal("0.00"),
            tds_deducted=Decimal("0.00"),
            currency=inv.currency,
            status="pending",
            accrued_date=inv.issue_date,
            linked_invoice_id=inv.id,
        )
        record_audit_event(
            "invoice.created",
            "Invoice",
            inv.id,
            actor=request.user,
            workspace=request.active_workspace,
            request=request,
            metadata={"invoice_number": inv.invoice_number, "total": str(total_amount)},
        )
        return Response(_serialize_invoice(inv), status=status.HTTP_201_CREATED)


class InvoiceRecordPaymentView(APIView):
    permission_classes = [IsFinanceAuthorized]

    @transaction.atomic
    def post(self, request, invoice_id):
        inv = Invoice.objects.select_for_update().filter(id=invoice_id, workspace=request.active_workspace).first()
        if not inv:
            return Response({"detail": "Invoice not found."}, status=status.HTTP_404_NOT_FOUND)

        amount = Decimal(str(request.data.get("amount", 0)))
        tds_withheld = Decimal(str(request.data.get("tds_withheld", 0)))
        if amount <= 0 and tds_withheld <= 0:
            return Response({"detail": "Payment amount must be positive."}, status=status.HTTP_400_BAD_REQUEST)

        pay_date = request.data.get("payment_date") or timezone.now().date()
        Payment.objects.create(
            workspace=request.active_workspace,
            invoice=inv,
            amount=amount,
            tds_withheld=tds_withheld,
            payment_date=pay_date,
            reference=request.data.get("reference", ""),
        )

        inv.amount_paid = inv.amount_paid + amount
        settled = inv.amount_paid + tds_withheld
        if inv.amount_paid >= (inv.total_amount - inv.tds_expected):
            inv.status = "paid"
        elif settled > 0:
            inv.status = "partial"
        inv.save(update_fields=["amount_paid", "status"])

        # Reconcile linked RevenueRecord without creating a duplicate revenue entry
        rev = RevenueRecord.objects.filter(workspace=request.active_workspace, linked_invoice_id=inv.id).first()
        if rev:
            rev.amount_received = min(rev.amount, rev.amount_received + amount)
            rev.tds_deducted = rev.tds_deducted + tds_withheld
            rev.status = "paid" if inv.status == "paid" else "partial"
            rev.received_date = pay_date
            rev.save(update_fields=["amount_received", "tds_deducted", "status", "received_date"])

        record_audit_event(
            "invoice.payment_recorded",
            "Invoice",
            inv.id,
            actor=request.user,
            workspace=request.active_workspace,
            request=request,
            metadata={"amount": str(amount), "tds_withheld": str(tds_withheld)},
        )
        return Response(_serialize_invoice(inv))


class InvoicePDFView(APIView):
    permission_classes = [IsFinanceAuthorized]

    def get(self, request, invoice_id):
        inv = Invoice.objects.prefetch_related("items").filter(id=invoice_id, workspace=request.active_workspace).first()
        if not inv:
            return Response({"detail": "Invoice not found."}, status=status.HTTP_404_NOT_FOUND)

        buf = io.BytesIO()
        p = canvas.Canvas(buf, pagesize=A4)
        width, height = A4

        # Rosewood Clay Header Band
        p.setFillColor(colors.HexColor("#F6F6EA"))
        p.rect(0, 0, width, height, fill=1, stroke=0)
        p.setFillColor(colors.HexColor("#9A6164"))
        p.rect(0, height - 90, width, 90, fill=1, stroke=0)

        p.setFillColor(colors.HexColor("#F6F6EA"))
        p.setFont("Helvetica-Bold", 20)
        p.drawString(48, height - 48, "MUSEPILOT INVOICE")
        p.setFont("Helvetica", 10)
        p.drawString(48, height - 68, f"{request.active_workspace.name}  |  Invoice #{inv.invoice_number}")

        p.setFillColor(colors.HexColor("#352C29"))
        y = height - 130
        p.setFont("Helvetica-Bold", 11)
        p.drawString(48, y, f"Bill To: {inv.client_name}")
        p.setFont("Helvetica", 10)
        if inv.client_email:
            p.drawString(48, y - 16, inv.client_email)
        if inv.client_gstin:
            p.drawString(48, y - 32, f"Client GSTIN: {inv.client_gstin}")

        p.drawString(360, y, f"Issue Date: {inv.issue_date}")
        p.drawString(360, y - 16, f"Due Date: {inv.due_date}")
        p.drawString(360, y - 32, f"Status: {inv.status.upper()}")

        y -= 75
        p.setStrokeColor(colors.HexColor("#8A7161"))
        p.line(48, y, width - 48, y)
        y -= 20
        p.setFont("Helvetica-Bold", 10)
        p.drawString(48, y, "Description")
        p.drawString(330, y, "Qty")
        p.drawString(390, y, "Rate")
        p.drawString(475, y, "Amount")
        y -= 10
        p.line(48, y, width - 48, y)

        p.setFont("Helvetica", 10)
        for item in inv.items.all():
            y -= 22
            p.drawString(48, y, item.description[:48])
            p.drawString(330, y, str(item.quantity))
            p.drawString(390, y, f"{inv.currency} {item.unit_price}")
            p.drawString(475, y, f"{inv.currency} {item.line_total}")

        y -= 35
        p.line(330, y, width - 48, y)
        y -= 20
        p.drawString(350, y, f"Subtotal: {inv.currency} {inv.subtotal}")
        y -= 16
        p.drawString(350, y, f"GST ({inv.gst_rate}%): {inv.currency} {inv.gst_amount}")
        y -= 16
        p.drawString(350, y, f"Expected TDS ({inv.tds_rate}%): {inv.currency} {inv.tds_expected}")
        y -= 20
        p.setFont("Helvetica-Bold", 12)
        p.drawString(350, y, f"Total Invoice: {inv.currency} {inv.total_amount}")

        p.showPage()
        p.save()
        buf.seek(0)
        response = HttpResponse(buf.getvalue(), content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{inv.invoice_number}.pdf"'
        return response
