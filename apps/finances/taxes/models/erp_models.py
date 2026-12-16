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


class ERPParty(models.Model):
    ROLE_CHOICES = [("CUSTOMER", "Customer"), ("VENDOR", "Vendor"), ("BOTH", "Both (Customer & Vendor)")]
    GST_TREATMENT = [
        ("REGULAR", "Registered Business - Regular"),
        ("COMPOSITION", "Registered Business - Composition"),
        ("UNREGISTERED", "Unregistered / Consumer"),
        ("OVERSEAS", "Overseas / Export"),
        ("SEZ", "SEZ"),
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_parties")
    linked_user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="erp_party_links"
    )
    name = models.CharField(max_length=160)
    party_role = models.CharField(max_length=16, choices=ROLE_CHOICES, default="BOTH")
    phone = models.CharField(max_length=30, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    gstin = models.CharField(max_length=20, blank=True, default="")
    gst_treatment = models.CharField(max_length=20, choices=GST_TREATMENT, default="UNREGISTERED")
    place_of_supply = models.CharField(max_length=4, default="33")
    is_msme = models.BooleanField(default=False)
    udyam_number = models.CharField(max_length=40, blank=True, default="")
    tds_section = models.CharField(max_length=16, blank=True, default="")
    tds_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    payment_terms_days = models.PositiveIntegerField(default=30)
    credit_limit = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    opening_balance = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    billing_address = models.TextField(blank=True, default="")
    shipping_address = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name", "id"]

    def __str__(self):
        return f"{self.name} ({self.party_role})"


class ERPBOMItem(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_bom_items")
    finished_item = models.ForeignKey(ERPItem, on_delete=models.CASCADE, related_name="bom_components")
    raw_item = models.ForeignKey(ERPItem, on_delete=models.CASCADE, related_name="used_in_boms")
    qty_required = models.DecimalField(max_digits=12, decimal_places=4, default=Decimal("1.0000"))
    wastage_pct = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    line_type = models.CharField(max_length=16, default="MATERIAL")
    job_work_vendor = models.ForeignKey(ERPParty, on_delete=models.SET_NULL, null=True, blank=True)
    job_work_charge = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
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


class ERPSalesDocument(models.Model):
    DOC_TYPES = [
        ("QUOTE", "Quote / Estimate"),
        ("SALES_ORDER", "Sales Order"),
        ("INVOICE", "Tax Invoice"),
        ("BILL_OF_SUPPLY", "Bill of Supply"),
        ("RETAINER", "Retainer / Advance Invoice"),
        ("CREDIT_NOTE", "Credit Note"),
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_sales_docs")
    doc_type = models.CharField(max_length=20, choices=DOC_TYPES, default="INVOICE")
    doc_number = models.CharField(max_length=40, db_index=True)
    party = models.ForeignKey(ERPParty, on_delete=models.SET_NULL, null=True, blank=True, related_name="sales_docs")
    party_name = models.CharField(max_length=160, default="Customer")
    party_gstin = models.CharField(max_length=20, blank=True, default="")
    place_of_supply = models.CharField(max_length=4, default="33")
    source_doc = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True)
    doc_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(null=True, blank=True)
    items_json = models.JSONField(default=list)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    discount_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    cgst_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    sgst_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    igst_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    tds_tcs_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    grand_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    amount_paid = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=24, default="DRAFT")
    eway_bill_no = models.CharField(max_length=40, blank=True, default="")
    irn = models.CharField(max_length=80, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-doc_date", "-id"]


class ERPDeliveryChallan(models.Model):
    DIRECTIONS = [("OUTWARD", "Outward DC"), ("INWARD", "Inward DC")]
    TYPES = [
        ("JOB_WORK_RETURNABLE", "Job Work (Returnable)"),
        ("SAMPLE_TEST_RETURNABLE", "Sample / Test (Before Quote)"),
        ("APPROVAL_RETURNABLE", "Goods on Approval (Returnable)"),
        ("NON_RETURNABLE", "Non-Returnable Dispatch"),
        ("BRANCH_TRANSFER", "Branch / Warehouse Transfer"),
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_challans")
    dc_direction = models.CharField(max_length=12, choices=DIRECTIONS, default="OUTWARD")
    dc_type = models.CharField(max_length=24, choices=TYPES, default="JOB_WORK_RETURNABLE")
    dc_number = models.CharField(max_length=40, db_index=True)
    party = models.ForeignKey(ERPParty, on_delete=models.SET_NULL, null=True, blank=True, related_name="challans")
    party_name = models.CharField(max_length=160, default="Party")
    dc_date = models.DateField(default=timezone.localdate)
    items_json = models.JSONField(default=list)
    total_value = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    vehicle_no = models.CharField(max_length=40, blank=True, default="")
    transporter = models.CharField(max_length=120, blank=True, default="")
    eway_bill_no = models.CharField(max_length=40, blank=True, default="")
    status = models.CharField(max_length=24, default="OPEN")
    converted_invoice = models.ForeignKey(ERPSalesDocument, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-dc_date", "-id"]


class ERPPurchaseDocument(models.Model):
    DOC_TYPES = [
        ("PO", "Purchase Order"),
        ("BILL", "Vendor Bill"),
        ("EXPENSE", "Expense"),
        ("VENDOR_CREDIT", "Vendor Credit / Debit Note"),
        ("BILL_OF_ENTRY", "Bill of Entry (Import)"),
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_purchase_docs")
    doc_type = models.CharField(max_length=20, choices=DOC_TYPES, default="BILL")
    doc_number = models.CharField(max_length=40, db_index=True)
    party = models.ForeignKey(ERPParty, on_delete=models.SET_NULL, null=True, blank=True, related_name="purchase_docs")
    party_name = models.CharField(max_length=160, default="Vendor")
    party_gstin = models.CharField(max_length=20, blank=True, default="")
    place_of_supply = models.CharField(max_length=4, default="33")
    source_po = models.ForeignKey("self", on_delete=models.SET_NULL, null=True, blank=True)
    doc_date = models.DateField(default=timezone.localdate)
    due_date = models.DateField(null=True, blank=True)
    items_json = models.JSONField(default=list)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    cgst_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    sgst_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    igst_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    tds_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    grand_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    amount_paid = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    itc_eligible = models.BooleanField(default=True)
    gstr2b_status = models.CharField(max_length=20, default="PENDING")
    status = models.CharField(max_length=24, default="OPEN")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-doc_date", "-id"]


class ERPPaymentRecord(models.Model):
    DIRECTIONS = [("RECEIVED", "Payment Received"), ("MADE", "Payment Made")]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_payments")
    payment_direction = models.CharField(max_length=12, choices=DIRECTIONS, default="RECEIVED")
    party = models.ForeignKey(ERPParty, on_delete=models.SET_NULL, null=True, blank=True, related_name="payments")
    party_name = models.CharField(max_length=160, default="Party")
    payment_date = models.DateField(default=timezone.localdate)
    payment_mode = models.CharField(max_length=20, default="UPI")
    reference_no = models.CharField(max_length=80, blank=True, default="")
    amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    tds_deducted = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    sales_doc = models.ForeignKey(ERPSalesDocument, on_delete=models.SET_NULL, null=True, blank=True)
    purchase_doc = models.ForeignKey(ERPPurchaseDocument, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-payment_date", "-id"]


class ERPAccountLock(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_locks")
    module_name = models.CharField(max_length=20, default="ALL")
    lock_date = models.DateField()
    reason = models.CharField(max_length=255, blank=True, default="")
    is_locked = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("owner", "module_name")


class ERPPriceList(models.Model):
    LIST_TYPE = [("SALE", "Sales Price List"), ("PURCHASE", "Purchase Price List")]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_price_lists")
    name = models.CharField(max_length=160)
    list_type = models.CharField(max_length=16, choices=LIST_TYPE, default="SALE")
    adjustment_pct = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    items_json = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ERPInventoryAdjustment(models.Model):
    ADJ_TYPE = [("QTY", "Quantity Adjustment"), ("VALUE", "Value Adjustment")]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_inv_adjustments")
    item = models.ForeignKey(ERPItem, on_delete=models.CASCADE, related_name="adjustments")
    adjustment_type = models.CharField(max_length=12, choices=ADJ_TYPE, default="QTY")
    qty_delta = models.DecimalField(max_digits=14, decimal_places=3, default=0)
    value_delta = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    reason = models.CharField(max_length=255, default="Stocktake / Damaged")
    adjusted_at = models.DateTimeField(auto_now_add=True)


class ERPAccountHead(models.Model):
    ACC_TYPES = [
        ("ASSET", "Asset"),
        ("LIABILITY", "Liability"),
        ("EQUITY", "Equity"),
        ("INCOME", "Income"),
        ("EXPENSE", "Expense"),
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_accounts")
    code = models.CharField(max_length=24)
    name = models.CharField(max_length=160)
    account_type = models.CharField(max_length=16, choices=ACC_TYPES, default="EXPENSE")
    opening_balance = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    is_system = models.BooleanField(default=False)

    class Meta:
        unique_together = [("owner", "code")]


class ERPManualJournal(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_journals")
    journal_number = models.CharField(max_length=48)
    journal_date = models.DateField()
    notes = models.CharField(max_length=255, blank=True, default="")
    lines_json = models.JSONField(default=list, blank=True)
    total_debit = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    total_credit = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    status = models.CharField(max_length=16, default="POSTED")
    created_at = models.DateTimeField(auto_now_add=True)


class ERPBudget(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_budgets")
    name = models.CharField(max_length=160)
    fiscal_year = models.CharField(max_length=24, default="2026-27")
    period = models.CharField(max_length=16, default="MONTHLY")
    allocations_json = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ERPProject(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_projects")
    name = models.CharField(max_length=180)
    party = models.ForeignKey(ERPParty, on_delete=models.SET_NULL, null=True, blank=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=24, default="ACTIVE")
    created_at = models.DateTimeField(auto_now_add=True)


class ERPTimesheet(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_timesheets")
    project = models.ForeignKey(ERPProject, on_delete=models.CASCADE, related_name="timesheets")
    task_name = models.CharField(max_length=180)
    work_date = models.DateField()
    hours = models.DecimalField(max_digits=6, decimal_places=2, default=1)
    is_billable = models.BooleanField(default=True)
    is_billed = models.BooleanField(default=False)
    notes = models.CharField(max_length=255, blank=True, default="")


class ERPDocumentVault(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_vault_docs")
    title = models.CharField(max_length=180)
    category = models.CharField(max_length=48, default="INVOICE_ATTACHMENT")
    file_url = models.CharField(max_length=500, blank=True, default="")
    linked_ref = models.CharField(max_length=120, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)


class ERPWorkflowRule(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="erp_workflows")
    name = models.CharField(max_length=180)
    trigger_event = models.CharField(max_length=64, default="INVOICE_OVERDUE")
    condition_text = models.CharField(max_length=255, blank=True, default="")
    action_type = models.CharField(max_length=64, default="SEND_REMINDER")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
