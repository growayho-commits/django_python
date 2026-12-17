import secrets
from django.conf import settings
from django.db import models


def _gen_share_token():
    return secrets.token_urlsafe(24)


class SenderEmailProfile(models.Model):
    TIER_CHOICES = [
        ("tier1", "Tier 1: Brovex Sender + Reply-To"),
        ("tier2", "Tier 2: Verified Domain (DKIM)"),
        ("tier3", "Tier 3: Custom SMTP"),
    ]
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sender_email_profile",
    )
    tier = models.CharField(max_length=12, choices=TIER_CHOICES, default="tier1")
    sender_display_name = models.CharField(max_length=120, blank=True, default="")
    reply_to_email = models.EmailField(blank=True, default="")
    reply_to_verified = models.BooleanField(default=True)
    # Advanced settings (hidden by default)
    custom_smtp_host = models.CharField(max_length=150, blank=True, default="")
    custom_smtp_port = models.PositiveIntegerField(default=587)
    custom_smtp_user = models.CharField(max_length=150, blank=True, default="")
    custom_smtp_password = models.CharField(max_length=255, blank=True, default="")
    dkim_domain = models.CharField(max_length=150, blank=True, default="")
    dkim_verified = models.BooleanField(default=False)
    allow_team_own_email = models.BooleanField(default=False)
    cc_owner_email = models.BooleanField(default=False)
    # Seller UX auto-remember last choice
    last_whatsapp_mode = models.CharField(
        max_length=8,
        choices=[("PDF", "PDF Only"), ("LINK", "Link Only")],
        default="LINK",
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"SenderEmailProfile({self.owner_id}, {self.tier})"


class CustomerContactPerson(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="customer_contact_persons",
    )
    party_name = models.CharField(max_length=180, db_index=True)
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True, default="")
    whatsapp_number = models.CharField(max_length=24, blank=True, default="")
    is_primary = models.BooleanField(default=False)
    receive_quotes = models.BooleanField(default=True)
    receive_sales_orders = models.BooleanField(default=True)
    receive_delivery_challans = models.BooleanField(default=True)
    receive_invoices = models.BooleanField(default=True)
    receive_statements = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.party_name})"


class DocumentEmailTemplate(models.Model):
    DOC_TYPES = [
        ("QUOTATION", "Quotation / Estimate"),
        ("SALES_ORDER", "Sales Order"),
        ("DELIVERY_CHALLAN", "Delivery Challan"),
        ("INVOICE", "Tax Invoice"),
        ("STATEMENT", "Customer Statement"),
    ]
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="doc_email_templates",
    )
    doc_type = models.CharField(max_length=24, choices=DOC_TYPES)
    subject = models.CharField(max_length=200)
    body_text = models.TextField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("owner", "doc_type")]

    def __str__(self):
        return f"{self.doc_type} template ({self.owner_id})"


class DocumentShareLog(models.Model):
    CHANNEL_CHOICES = [("EMAIL", "Email"), ("WHATSAPP", "WhatsApp")]
    MODE_CHOICES = [("EMAIL", "Email Letter + PDF"), ("PDF", "WhatsApp PDF Only"), ("LINK", "WhatsApp Link Only")]
    STATUS_CHOICES = [("SENT", "Sent"), ("DELIVERED", "Delivered"), ("READ", "Read"), ("VIEWED", "Viewed"), ("FAILED", "Failed")]

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="doc_share_logs",
    )
    sent_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="doc_shares_sent",
    )
    doc_type = models.CharField(max_length=24, default="INVOICE")
    doc_id = models.PositiveIntegerField(default=0)
    doc_number = models.CharField(max_length=80, blank=True, default="")
    party_name = models.CharField(max_length=180, blank=True, default="")
    seller_name = models.CharField(max_length=180, blank=True, default="")
    share_token = models.CharField(max_length=64, unique=True, default=_gen_share_token, db_index=True)
    channel = models.CharField(max_length=12, choices=CHANNEL_CHOICES)
    share_mode = models.CharField(max_length=12, choices=MODE_CHOICES, default="LINK")
    recipients = models.CharField(max_length=255, blank=True, default="")
    amount_display = models.CharField(max_length=40, blank=True, default="")
    pdf_print_url = models.CharField(max_length=255, blank=True, default="")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="SENT")
    error_message = models.CharField(max_length=255, blank=True, default="")
    viewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def smart_pdf_filename(self) -> str:
        safe_doc = "".join(c if c.isalnum() or c in "-_" else "-" for c in (self.doc_number or f"{self.doc_type}-{self.doc_id}")).strip("-")
        safe_sel = "".join(c if c.isalnum() or c in "-_" else "-" for c in (self.seller_name or "Brovex")).strip("-")
        return f"{safe_doc}_{safe_sel}.pdf"
