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
