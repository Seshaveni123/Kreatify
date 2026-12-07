import uuid
from decimal import Decimal
from django.db import models
from apps.workspaces.models import Workspace


class TaxProfile(models.Model):
    REGIME_CHOICES = [("new", "New Tax Regime (u/s 115BAC)"), ("old", "Old Tax Regime")]
    RESIDENTIAL_CHOICES = [("resident", "Resident Indian"), ("nri", "Non-Resident")]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.OneToOneField(Workspace, on_delete=models.CASCADE, related_name="tax_profile")
    financial_year = models.CharField(max_length=10, default="2025-26")
    residential_status = models.CharField(max_length=20, choices=RESIDENTIAL_CHOICES, default="resident")
    preferred_regime = models.CharField(max_length=10, choices=REGIME_CHOICES, default="new")
    use_presumptive_44ada = models.BooleanField(default=True)
    gst_registered = models.BooleanField(default=False)
    gstin = models.CharField(max_length=20, blank=True)
    section_80c_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    section_80d_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    other_income = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    advance_tax_paid = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    eligible_gst_itc = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    updated_at = models.DateTimeField(auto_now=True)


class TaxCalculationRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="tax_calculations")
    financial_year = models.CharField(max_length=10)
    regime = models.CharField(max_length=10)
    rule_version = models.CharField(max_length=40)
    gross_receipts = models.DecimalField(max_digits=14, decimal_places=2)
    taxable_income = models.DecimalField(max_digits=14, decimal_places=2)
    total_tax_liability = models.DecimalField(max_digits=14, decimal_places=2)
    tds_credits = models.DecimalField(max_digits=14, decimal_places=2)
    net_payable_or_refund = models.DecimalField(max_digits=14, decimal_places=2)
    breakdown = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
