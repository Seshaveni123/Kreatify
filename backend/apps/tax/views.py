from decimal import Decimal
from django.db.models import Sum
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.finance.models import Expense, RevenueRecord
from apps.invoices.models import Invoice
from apps.tax.engine import calculate_india_tax
from apps.tax.models import TaxCalculationRecord, TaxProfile
from common.permissions import IsFinanceAuthorized


class TaxSummaryEstimateView(APIView):
    permission_classes = [IsFinanceAuthorized]

    def _compute_for_workspace(self, ws, overrides=None):
        profile, _ = TaxProfile.objects.get_or_create(workspace=ws)
        overrides = overrides or {}

        fy = overrides.get("financial_year", profile.financial_year)
        regime = overrides.get("regime", profile.preferred_regime)
        use_44ada = overrides.get("use_presumptive_44ada", profile.use_presumptive_44ada)

        revs = RevenueRecord.objects.filter(workspace=ws)
        exps = Expense.objects.filter(workspace=ws, is_business_expense=True, is_deductible=True)
        invs = Invoice.objects.filter(workspace=ws)

        gross_receipts = revs.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        tds_credits = revs.aggregate(total=Sum("tds_deducted"))["total"] or Decimal("0.00")
        deductible_expenses = exps.aggregate(total=Sum("amount"))["total"] or Decimal("0.00")
        gst_collected = invs.aggregate(total=Sum("gst_amount"))["total"] or Decimal("0.00")

        result = calculate_india_tax(
            financial_year=fy,
            regime=regime,
            residential_status=profile.residential_status,
            gross_business_receipts=gross_receipts,
            other_income=Decimal(str(overrides.get("other_income", profile.other_income))),
            eligible_business_expenses=deductible_expenses,
            use_presumptive_44ada=bool(use_44ada),
            section_80c=Decimal(str(overrides.get("section_80c_deduction", profile.section_80c_deduction))),
            section_80d=Decimal(str(overrides.get("section_80d_deduction", profile.section_80d_deduction))),
            tds_credits=tds_credits,
            advance_tax_paid=Decimal(str(overrides.get("advance_tax_paid", profile.advance_tax_paid))),
            gst_collected=gst_collected,
            eligible_gst_itc=Decimal(str(overrides.get("eligible_gst_itc", profile.eligible_gst_itc))),
        )
        return profile, result

    def get(self, request):
        profile, estimate = self._compute_for_workspace(request.active_workspace)
        return Response(
            {
                "profile": {
                    "financial_year": profile.financial_year,
                    "residential_status": profile.residential_status,
                    "preferred_regime": profile.preferred_regime,
                    "use_presumptive_44ada": profile.use_presumptive_44ada,
                    "gst_registered": profile.gst_registered,
                    "gstin": profile.gstin,
                    "section_80c_deduction": float(profile.section_80c_deduction),
                    "section_80d_deduction": float(profile.section_80d_deduction),
                    "other_income": float(profile.other_income),
                    "advance_tax_paid": float(profile.advance_tax_paid),
                    "eligible_gst_itc": float(profile.eligible_gst_itc),
                },
                "estimate": estimate,
            }
        )

    def post(self, request):
        profile, _ = TaxProfile.objects.get_or_create(workspace=request.active_workspace)
        for field in (
            "financial_year",
            "residential_status",
            "preferred_regime",
            "use_presumptive_44ada",
            "gst_registered",
            "gstin",
        ):
            if field in request.data:
                setattr(profile, field, request.data[field])
        for dec_field in (
            "section_80c_deduction",
            "section_80d_deduction",
            "other_income",
            "advance_tax_paid",
            "eligible_gst_itc",
        ):
            if dec_field in request.data:
                setattr(profile, dec_field, Decimal(str(request.data[dec_field])))
        profile.save()

        _, estimate = self._compute_for_workspace(request.active_workspace)
        TaxCalculationRecord.objects.create(
            workspace=request.active_workspace,
            financial_year=estimate["financial_year"],
            regime=estimate["regime"],
            rule_version=estimate["rule_version"],
            gross_receipts=Decimal(str(estimate["gross_business_receipts"])),
            taxable_income=Decimal(str(estimate["taxable_income"])),
            total_tax_liability=Decimal(str(estimate["total_tax_liability"])),
            tds_credits=Decimal(str(estimate["tds_credits"])),
            net_payable_or_refund=Decimal(str(estimate["remaining_payable"] - estimate["estimated_refund"])),
            breakdown=estimate,
        )
        return Response({"estimate": estimate})
