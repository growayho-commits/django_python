from django.conf import settings
from django.db import models
from django.utils import timezone


class JournalEntry(models.Model):
    ACCOUNT_HEADS = (
        ("cash", "Cash in Hand"),
        ("bank_upi", "Bank / UPI Account"),
        ("receivable", "Accounts Receivable (Khata)"),
        ("inventory", "Inventory / Purchases"),
        ("input_itc", "Input GST (Eligible ITC)"),
        ("expense", "Operating Expenses"),
        ("sales", "Sales Revenue"),
        ("output_gst", "Output GST Payable"),
        ("payable", "Accounts Payable"),
        ("capital", "Owner Capital / Equity"),
    )
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="journal_entries")
    entry_date = models.DateField(default=timezone.localdate)
    voucher_no = models.CharField(max_length=40, unique=True)
    debit_head = models.CharField(max_length=30, choices=ACCOUNT_HEADS)
    credit_head = models.CharField(max_length=30, choices=ACCOUNT_HEADS)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    gst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_itc_eligible = models.BooleanField(default=False)
    narration = models.CharField(max_length=255, blank=True, default="")
    source_ref = models.CharField(max_length=80, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-entry_date", "-id"]
