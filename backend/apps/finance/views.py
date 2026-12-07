import hashlib
import re
from decimal import Decimal
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.models import record_audit_event
from apps.brands.models import Brand
from apps.campaigns.models import Campaign
from apps.finance.models import Expense, ExpenseReceipt, RevenueRecord
from common.file_security import validate_uploaded_file
from common.permissions import IsFinanceAuthorized


def _extract_receipt_ocr(uploaded_file, original_name: str):
    """Attempt OCR via pytesseract if image & tesseract installed; fallback to safe metadata extraction."""
    text = ""
    if uploaded_file.content_type in ("image/jpeg", "image/png", "image/webp"):
        try:
            from PIL import Image
            import pytesseract
            uploaded_file.seek(0)
            img = Image.open(uploaded_file)
            text = pytesseract.image_to_string(img)
        except Exception:
            text = ""
        finally:
            uploaded_file.seek(0)

    amount_match = re.search(r"(?:INR|Rs\.?|₹)\s*([0-9,]+(?:\.[0-9]{1,2})?)", text or original_name, re.I)
    amount = amount_match.group(1).replace(",", "") if amount_match else "0.00"

    date_match = re.search(r"(\d{4}-\d{2}-\d{2})", text or original_name)
    date_val = date_match.group(1) if date_match else timezone.now().date().isoformat()

    vendor = original_name.rsplit(".", 1)[0].replace("_", " ").replace("-", " ")[:60].title()
    lower_txt = (text + " " + original_name).lower()
    suggested_cat = "other"
    if any(k in lower_txt for k in ("adobe", "canva", "notion", "software", "saas")):
        suggested_cat = "software_subscriptions"
    elif any(k in lower_txt for k in ("uber", "ola", "flight", "indigo", "travel")):
        suggested_cat = "travel"
    elif any(k in lower_txt for k in ("camera", "lens", "sony", "mic", "light")):
        suggested_cat = "equipment"

    return {
        "vendor": vendor or "Scanned Vendor",
        "amount": amount,
        "expense_date": date_val,
        "suggested_category": suggested_cat,
        "ocr_engine": "tesseract" if text else "filename_metadata_fallback",
    }


class ExpenseListCreateView(APIView):
    permission_classes = [IsFinanceAuthorized]

    def get(self, request):
        qs = Expense.objects.select_related("campaign").filter(workspace=request.active_workspace)
        cat = request.query_params.get("category")
        if cat:
            qs = qs.filter(category=cat)
        return Response(
            {
                "results": [
                    {
                        "id": str(e.id),
                        "vendor": e.vendor,
                        "category": e.category,
                        "amount": float(e.amount),
                        "currency": e.currency,
                        "expense_date": e.expense_date.isoformat(),
                        "campaign_id": str(e.campaign_id) if e.campaign_id else None,
                        "campaign_name": e.campaign.name if e.campaign else None,
                        "is_business_expense": e.is_business_expense,
                        "is_deductible": e.is_deductible,
                        "is_recurring": e.is_recurring,
                        "is_paid": e.is_paid,
                        "notes": e.notes,
                    }
                    for e in qs
                ]
            }
        )

    @transaction.atomic
    def post(self, request):
        vendor = (request.data.get("vendor") or "").strip()
        amount = request.data.get("amount")
        expense_date = request.data.get("expense_date") or timezone.now().date().isoformat()
        if not vendor or amount is None:
            return Response({"detail": "Vendor and amount are required."}, status=status.HTTP_400_BAD_REQUEST)

        campaign = None
        if request.data.get("campaign_id"):
            campaign = Campaign.objects.filter(
                id=request.data["campaign_id"], workspace=request.active_workspace
            ).first()

        exp = Expense.objects.create(
            workspace=request.active_workspace,
            campaign=campaign,
            vendor=vendor,
            category=request.data.get("category", "other"),
            amount=Decimal(str(amount)),
            currency=request.data.get("currency", request.active_workspace.currency),
            expense_date=expense_date,
            is_business_expense=bool(request.data.get("is_business_expense", True)),
            is_deductible=bool(request.data.get("is_deductible", True)),
            is_recurring=bool(request.data.get("is_recurring", False)),
            is_paid=bool(request.data.get("is_paid", True)),
            notes=request.data.get("notes", ""),
            receipt_hash=request.data.get("receipt_hash", ""),
        )
        record_audit_event(
            "finance.expense_created",
            "Expense",
            exp.id,
            actor=request.user,
            workspace=request.active_workspace,
            request=request,
            metadata={"amount": str(exp.amount), "vendor": exp.vendor},
        )
        return Response({"id": str(exp.id), "vendor": exp.vendor, "amount": float(exp.amount)}, status=201)


class ExpenseDetailView(APIView):
    permission_classes = [IsFinanceAuthorized]

    def delete(self, request, expense_id):
        deleted, _ = Expense.objects.filter(id=expense_id, workspace=request.active_workspace).delete()
        if not deleted:
            return Response({"detail": "Expense not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ReceiptOCRUploadView(APIView):
    permission_classes = [IsFinanceAuthorized]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response({"detail": "Receipt file is required."}, status=status.HTTP_400_BAD_REQUEST)

        safe_name = validate_uploaded_file(uploaded)
        file_bytes = uploaded.read()
        file_hash = hashlib.sha256(file_bytes).hexdigest()
        uploaded.seek(0)

        duplicate = Expense.objects.filter(workspace=request.active_workspace, receipt_hash=file_hash).exists()
        extracted = _extract_receipt_ocr(uploaded, uploaded.name)
        uploaded.name = safe_name

        receipt = ExpenseReceipt.objects.create(
            workspace=request.active_workspace,
            file=uploaded,
            original_filename=safe_name,
            file_hash=file_hash,
            ocr_extracted_data=extracted,
        )
        return Response(
            {
                "receipt_id": str(receipt.id),
                "file_hash": file_hash,
                "duplicate_warning": duplicate,
                "extracted": extracted,
                "confirmation_required": True,
            },
            status=status.HTTP_201_CREATED,
        )


class RevenueListCreateView(APIView):
    permission_classes = [IsFinanceAuthorized]

    def get(self, request):
        qs = RevenueRecord.objects.select_related("brand", "campaign").filter(workspace=request.active_workspace)
        return Response(
            {
                "results": [
                    {
                        "id": str(r.id),
                        "source": r.source,
                        "description": r.description,
                        "brand_name": r.brand.name if r.brand else None,
                        "campaign_name": r.campaign.name if r.campaign else None,
                        "amount": float(r.amount),
                        "amount_received": float(r.amount_received),
                        "tds_deducted": float(r.tds_deducted),
                        "status": r.status,
                        "accrued_date": r.accrued_date.isoformat(),
                        "received_date": r.received_date.isoformat() if r.received_date else None,
                    }
                    for r in qs
                ]
            }
        )

    @transaction.atomic
    def post(self, request):
        desc = (request.data.get("description") or "").strip()
        amount = request.data.get("amount")
        if not desc or amount is None:
            return Response({"detail": "Description and amount are required."}, status=status.HTTP_400_BAD_REQUEST)

        amt = Decimal(str(amount))
        amt_rec = Decimal(str(request.data.get("amount_received", amt)))
        tds = Decimal(str(request.data.get("tds_deducted", "0.00")))
        status_val = "paid" if amt_rec >= amt else ("partial" if amt_rec > 0 else "pending")

        brand = Brand.objects.filter(id=request.data.get("brand_id"), workspace=request.active_workspace).first() if request.data.get("brand_id") else None
        campaign = Campaign.objects.filter(id=request.data.get("campaign_id"), workspace=request.active_workspace).first() if request.data.get("campaign_id") else None

        rev = RevenueRecord.objects.create(
            workspace=request.active_workspace,
            brand=brand,
            campaign=campaign,
            source=request.data.get("source", "brand_deal"),
            description=desc,
            amount=amt,
            amount_received=amt_rec,
            tds_deducted=tds,
            currency=request.data.get("currency", request.active_workspace.currency),
            status=status_val,
            accrued_date=request.data.get("accrued_date") or timezone.now().date().isoformat(),
            received_date=request.data.get("received_date") or (timezone.now().date().isoformat() if amt_rec > 0 else None),
        )
        record_audit_event(
            "finance.revenue_created",
            "RevenueRecord",
            rev.id,
            actor=request.user,
            workspace=request.active_workspace,
            request=request,
            metadata={"amount": str(rev.amount), "received": str(rev.amount_received)},
        )
        return Response({"id": str(rev.id), "amount": float(rev.amount), "status": rev.status}, status=201)


class ProfitLossSummaryView(APIView):
    permission_classes = [IsFinanceAuthorized]

    def get(self, request):
        ws = request.active_workspace
        revs = RevenueRecord.objects.filter(workspace=ws)
        exps = Expense.objects.filter(workspace=ws)

        accrued_income = revs.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        cash_received = revs.aggregate(total=Sum("amount_received"))["total"] or Decimal("0.00")
        tds_credits = revs.aggregate(total=Sum("tds_deducted"))["total"] or Decimal("0.00")
        outstanding_receivables = max(Decimal("0.00"), accrued_income - cash_received)

        total_expenses = exps.filter(is_business_expense=True).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        expenses_paid = exps.filter(is_business_expense=True, is_paid=True).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        unpaid_liabilities = max(Decimal("0.00"), total_expenses - expenses_paid)

        net_accrued_profit = accrued_income - total_expenses
        net_cash_flow = cash_received - expenses_paid

        return Response(
            {
                "currency": ws.currency,
                "accrued_income": float(accrued_income),
                "cash_received": float(cash_received),
                "outstanding_receivables": float(outstanding_receivables),
                "tds_credits": float(tds_credits),
                "total_business_expenses": float(total_expenses),
                "actual_expenses_paid": float(expenses_paid),
                "unpaid_liabilities": float(unpaid_liabilities),
                "net_accrued_profit": float(net_accrued_profit),
                "net_cash_flow": float(net_cash_flow),
                "profit_margin_pct": float(round((net_accrued_profit / accrued_income) * 100, 2)) if accrued_income > 0 else 0.0,
            }
        )
