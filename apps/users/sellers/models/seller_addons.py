from django.conf import settings
from django.db import models


class SellerAddonSubscription(models.Model):
    ADDON_CHOICES = (
        ('smart_pos', 'Smart POS (Offline + Online Sync)'),
        ('mini_manufacturing', 'Mini-Manufacturing & BOM ERP'),
        ('purchase_erp', 'Purchase, Vendor & Serial ERP'),
        ('accounts_khata', 'Complete Accounts & Credit Khata'),
        ('gst_filing', 'GST & Tax Filing (GSTR-1/3B)'),
        ('service_job_card', 'Service, Repair & Job-Card'),
        ('dropship_toolkit', 'Dropship & Social Reseller Toolkit'),
    )

    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='seller_addons')
    addon_code = models.CharField(max_length=50, choices=ADDON_CHOICES)
    is_active = models.BooleanField(default=True)
    plan_tier = models.CharField(max_length=30, default="pro")
    monthly_fee_inr = models.DecimalField(max_digits=8, decimal_places=2, default=299)
    activated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('seller', 'addon_code')

    def __str__(self):
        return f"{self.seller.email} - {self.get_addon_code_display()}"


class POSBill(models.Model):
    PAYMENT_MODES = (
        ('cash', 'Cash'),
        ('upi', 'UPI'),
        ('card', 'Card'),
        ('credit_khata', 'Credit / Khata (Udhar)'),
        ('split', 'Split Payment'),
    )

    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pos_bills')
    bill_number = models.CharField(max_length=40, unique=True)
    customer_name = models.CharField(max_length=120, blank=True, default='Walk-in Customer')
    customer_phone = models.CharField(max_length=20, blank=True, default='')
    payment_mode = models.CharField(max_length=20, choices=PAYMENT_MODES, default='cash')
    invoice_type = models.CharField(max_length=50, default='Bill of Supply (Non-GST)')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    balance_due = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f"{self.bill_number} - Rs.{self.total_amount}"


class POSBillItem(models.Model):
    bill = models.ForeignKey(POSBill, on_delete=models.CASCADE, related_name='items')
    catalogue = models.ForeignKey(
        'core_catalogs.CoreCatalogProfile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pos_items',
    )
    item_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    line_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.item_name} x {self.quantity}"


class SellerLedgerEntry(models.Model):
    ENTRY_TYPES = (
        ('sale_income', 'Sale Income'),
        ('expense', 'Business Expense'),
        ('khata_given', 'Credit Given (Udhar)'),
        ('khata_received', 'Credit Received'),
    )

    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ledger_entries')
    entry_type = models.CharField(max_length=20, choices=ENTRY_TYPES)
    party_name = models.CharField(max_length=120, blank=True, default='General')
    party_phone = models.CharField(max_length=20, blank=True, default='')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_mode = models.CharField(max_length=30, blank=True, default='cash')
    note = models.CharField(max_length=255, blank=True, default='')
    pos_bill = models.ForeignKey(POSBill, on_delete=models.SET_NULL, null=True, blank=True, related_name='ledger_entries')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f"{self.get_entry_type_display()} - {self.party_name}: {self.amount}"



class ManufacturingBOM(models.Model):
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='manufacturing_boms')
    finished_catalogue = models.ForeignKey(
        'core_catalogs.CoreCatalogProfile',
        on_delete=models.CASCADE,
        related_name='boms',
    )
    bom_name = models.CharField(max_length=160)
    raw_materials = models.JSONField(default=list, blank=True)
    estimated_unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f"{self.bom_name} -> {self.finished_catalogue.name}"


class ProductionBatch(models.Model):
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='production_batches')
    bom = models.ForeignKey(ManufacturingBOM, on_delete=models.CASCADE, related_name='batches')
    batch_code = models.CharField(max_length=60)
    produced_qty = models.PositiveIntegerField(default=1)
    expiry_date = models.DateField(blank=True, null=True)
    notes = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f"{self.batch_code} (+{self.produced_qty})"



class SellerPurchaseOrder(models.Model):
    STATUS_CHOICES = (
        ('ordered', 'Ordered'),
        ('received', 'Received & Stocked'),
    )

    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='seller_purchase_orders')
    po_number = models.CharField(max_length=50, unique=True)
    vendor_name = models.CharField(max_length=160)
    catalogue = models.ForeignKey('core_catalogs.CoreCatalogProfile', on_delete=models.SET_NULL, null=True, blank=True)
    item_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField(default=1)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    serial_numbers = models.JSONField(default=list, blank=True)
    warranty_months = models.PositiveIntegerField(default=12)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='received')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f"{self.po_number} - {self.item_name}"


class ServiceJobCard(models.Model):
    JOB_STATUS = (
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('ready', 'Ready for Delivery'),
        ('delivered', 'Delivered'),
    )

    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='service_job_cards')
    job_number = models.CharField(max_length=50, unique=True)
    customer_name = models.CharField(max_length=120)
    customer_phone = models.CharField(max_length=20, blank=True, default='')
    item_or_serial = models.CharField(max_length=160)
    issue_description = models.TextField(blank=True, default='')
    estimated_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    warranty_covered = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=JOB_STATUS, default='open')
    next_amc_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f"{self.job_number} - {self.customer_name}"


class DropshipOrderForward(models.Model):
    STATUS_CHOICES = (
        ('forwarded', 'Forwarded to Merchant'),
        ('dispatched', 'Dispatched'),
        ('delivered', 'Delivered'),
    )

    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dropship_forwards')
    reference_code = models.CharField(max_length=50, unique=True)
    merchant_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='received_dropships')
    catalogue = models.ForeignKey('core_catalogs.CoreCatalogProfile', on_delete=models.SET_NULL, null=True, blank=True)
    customer_name = models.CharField(max_length=120)
    customer_address = models.TextField()
    quantity = models.PositiveIntegerField(default=1)
    seller_margin = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='forwarded')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f"{self.reference_code} - {self.customer_name}"
