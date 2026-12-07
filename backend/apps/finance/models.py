import uuid
from decimal import Decimal
from django.db import models
from apps.brands.models import Brand
from apps.campaigns.models import Campaign
from apps.workspaces.models import Workspace


class Expense(models.Model):
    CATEGORY_CHOICES = [
        ("videographer", "Videographer"),
        ("video_editor", "Video Editor"),
        ("camera", "Camera"),
        ("equipment", "Equipment"),
        ("lighting", "Lighting"),
        ("travel", "Travel"),
        ("accommodation", "Accommodation"),
        ("location_rental", "Location Rental"),
        ("props", "Props"),
        ("clothing", "Clothing"),
        ("advertising", "Advertising"),
        ("software_subscriptions", "Software Subscriptions"),
        ("internet", "Internet"),
        ("storage", "Storage"),
        ("other", "Other Business Expenses"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="expenses")
    campaign = models.ForeignKey(
        Campaign, on_delete=models.SET_NULL, null=True, blank=True, related_name="expenses"
    )
    vendor = models.CharField(max_length=150)
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES, default="other")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="INR")
    expense_date = models.DateField(db_index=True)
    is_business_expense = models.BooleanField(default=True)
    is_deductible = models.BooleanField(default=True)
    is_recurring = models.BooleanField(default=False)
    is_paid = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    receipt_hash = models.CharField(max_length=64, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-expense_date", "-created_at"]


class ExpenseReceipt(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="receipts")
    expense = models.ForeignKey(Expense, on_delete=models.SET_NULL, null=True, blank=True, related_name="receipts")
    file = models.FileField(upload_to="receipts/%Y/%m/")
    original_filename = models.CharField(max_length=255)
    file_hash = models.CharField(max_length=64, db_index=True)
    ocr_extracted_data = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)


class RevenueRecord(models.Model):
    SOURCE_CHOICES = [
        ("brand_deal", "Brand Deal"),
        ("sponsored_post", "Sponsored Post"),
        ("affiliate", "Affiliate Commission"),
        ("platform_monetization", "Platform Monetization"),
        ("product_sales", "Product Sales"),
        ("other", "Other Creator Income"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("partial", "Partial"),
        ("paid", "Paid"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name="revenues")
    brand = models.ForeignKey(Brand, on_delete=models.SET_NULL, null=True, blank=True, related_name="revenues")
    campaign = models.ForeignKey(
        Campaign, on_delete=models.SET_NULL, null=True, blank=True, related_name="revenues"
    )
    source = models.CharField(max_length=32, choices=SOURCE_CHOICES, default="brand_deal")
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    amount_received = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    tds_deducted = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    currency = models.CharField(max_length=10, default="INR")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    accrued_date = models.DateField(db_index=True)
    received_date = models.DateField(null=True, blank=True)
    linked_invoice_id = models.UUIDField(null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-accrued_date", "-created_at"]
