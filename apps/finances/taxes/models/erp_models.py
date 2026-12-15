from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils import timezone


class ERPBusinessProfile(models.Model):
    REGIME_CHOICES = [
        ("REGULAR", "Regular GST"),
        ("COMPOSITION", "Composition Scheme"),
        ("NON_GST", "Unregistered / Non-GST"),
    ]
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_business_profile"
    )
    business_name = models.CharField(max_length=160, default="My Business")
    gstin = models.CharField(max_length=20, blank=True, default="")
    state_code = models.CharField(max_length=4, default="33")
    tax_regime = models.CharField(max_length=20, choices=REGIME_CHOICES, default="REGULAR")
    composition_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("1.00"))
    annual_turnover_inr = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    upi_id = models.CharField(max_length=120, blank=True, default="")
    phone = models.CharField(max_length=30, blank=True, default="")
    address = models.TextField(blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_free_tier(self):
        return (self.annual_turnover_inr or Decimal("0")) <= Decimal("15000000")

    def __str__(self):
        return f"{self.business_name} ({self.tax_regime})"


class ERPGSTRuleConfig(models.Model):
    rule_code = models.CharField(max_length=40, unique=True)
    effective_from = models.DateField(default=timezone.localdate)
    notification_no = models.CharField(max_length=120, blank=True, default="")
    composition_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("1.00"))
    unregistered_threshold_goods = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("4000000"))
    unregistered_threshold_services = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("2000000"))
    eway_bill_threshold = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("50000"))
    einvoice_turnover_threshold = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("50000000"))
    free_erp_turnover_cap = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("15000000"))
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-effective_from", "-id"]

    def __str__(self):
        return f"{self.rule_code} ({self.effective_from})"


class ERPItem(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_items")
    sku = models.CharField(max_length=64, blank=True, default="")
    name = models.CharField(max_length=200)
    hsn_sac = models.CharField(max_length=20, blank=True, default="")
    unit = models.CharField(max_length=20, default="pcs")
    mrp = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    sale_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    gst_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("5.00"))
    stock_qty = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("0.000"))
    reorder_level = models.DecimalField(max_digits=12, decimal_places=3, default=Decimal("5.000"))
    is_service = models.BooleanField(default=False)
    catalogue_ref_id = models.CharField(max_length=64, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return f"{self.name} ({self.sku})"


class ERPBOMItem(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_bom_items")
    finished_item = models.ForeignKey(ERPItem, on_delete=models.CASCADE, related_name="bom_components")
    raw_item = models.ForeignKey(ERPItem, on_delete=models.CASCADE, related_name="used_in_boms")
    qty_required = models.DecimalField(max_digits=12, decimal_places=4, default=Decimal("1.0000"))
    wastage_pct = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    notes = models.CharField(max_length=200, blank=True, default="")

    class Meta:
        unique_together = ("owner", "finished_item", "raw_item")


class ERPPOSBill(models.Model):
    STATUS_CHOICES = [("DRAFT", "Draft"), ("POSTED", "Posted"), ("CANCELLED", "Cancelled")]
    PAYMENT_CHOICES = [("CASH", "Cash"), ("UPI", "UPI"), ("CARD", "Card"), ("CREDIT", "Credit/Khata")]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_pos_bills")
    bill_number = models.CharField(max_length=40, db_index=True)
    bill_title = models.CharField(max_length=60, default="TAX INVOICE")
    customer_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="erp_pos_purchases"
    )
    customer_name = models.CharField(max_length=160, default="Walk-in Customer")
    customer_phone = models.CharField(max_length=30, blank=True, default="")
    customer_gstin = models.CharField(max_length=20, blank=True, default="")
    customer_state_code = models.CharField(max_length=4, default="33")
    payment_mode = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default="CASH")
    upi_discount_pct = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    items_json = models.JSONField(default=list)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    cgst_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    sgst_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    igst_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    discount_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    grand_total = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="DRAFT")
    created_at = models.DateTimeField(auto_now_add=True)
    posted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-id"]


class ERPKhataEntry(models.Model):
    PARTY_TYPES = [("CUSTOMER", "Customer (Receivable)"), ("SUPPLIER", "Supplier (Payable)")]
    ENTRY_TYPES = [
        ("CREDIT_GIVEN", "Credit Given (+)"),
        ("PAYMENT_RECEIVED", "Payment Received (-)"),
        ("PURCHASE_DUE", "Purchase Due (+)"),
        ("PAYMENT_MADE", "Payment Made (-)"),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_khata_entries")
    party_name = models.CharField(max_length=160)
    party_phone = models.CharField(max_length=30, blank=True, default="")
    party_type = models.CharField(max_length=20, choices=PARTY_TYPES, default="CUSTOMER")
    entry_type = models.CharField(max_length=24, choices=ENTRY_TYPES, default="CREDIT_GIVEN")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    reference_no = models.CharField(max_length=80, blank=True, default="")
    notes = models.CharField(max_length=255, blank=True, default="")
    entry_date = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-entry_date", "-id"]


class ERPPurchaseExpenseBill(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_purchase_bills")
    vendor_name = models.CharField(max_length=160)
    vendor_gstin = models.CharField(max_length=20, blank=True, default="")
    vendor_state_code = models.CharField(max_length=4, default="33")
    bill_number = models.CharField(max_length=60)
    bill_date = models.DateField(default=timezone.localdate)
    taxable_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    cgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    sgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    igst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    itc_eligible = models.BooleanField(default=True)
    serial_imei_list = models.TextField(blank=True, default="")
    notes = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-bill_date", "-id"]


class ERPBankStatementLine(models.Model):
    MATCH_CHOICES = [("UNMATCHED", "Unmatched"), ("MATCHED", "Matched"), ("IGNORED", "Ignored")]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_bank_lines")
    txn_date = models.DateField(default=timezone.localdate)
    description = models.CharField(max_length=255)
    reference_no = models.CharField(max_length=80, blank=True, default="")
    credit_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    debit_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    matched_pos_bill = models.ForeignKey(ERPPOSBill, on_delete=models.SET_NULL, null=True, blank=True)
    match_status = models.CharField(max_length=20, choices=MATCH_CHOICES, default="UNMATCHED")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-txn_date", "-id"]


class ERPRecurringInvoiceRule(models.Model):
    FREQ_CHOICES = [
        ("WEEKLY", "Weekly"),
        ("MONTHLY", "Monthly"),
        ("QUARTERLY", "Quarterly"),
        ("YEARLY", "Yearly"),
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_recurring_rules")
    customer_name = models.CharField(max_length=160)
    customer_phone = models.CharField(max_length=30, blank=True, default="")
    customer_gstin = models.CharField(max_length=20, blank=True, default="")
    frequency = models.CharField(max_length=20, choices=FREQ_CHOICES, default="MONTHLY")
    items_json = models.JSONField(default=list)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    next_run_date = models.DateField(default=timezone.localdate)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["next_run_date", "-id"]
