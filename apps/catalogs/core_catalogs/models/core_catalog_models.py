import uuid
from django.conf import settings
from django.db import models
from django.utils.text import slugify


class CoreCatalogProfile(models.Model):
    class UnitChoices(models.TextChoices):
        PIECE = 'pc', 'Piece'
        UNIT = 'unit', 'Unit'
        BOX = 'box', 'Box'
        KG = 'kg', 'Kilogram'
        LITER = 'ltr', 'Liter'
        SET = 'set', 'Set'

    class DeliveryScopeChoices(models.TextChoices):
        PINCODE = 'pincode', 'Specific Pincode(s)'
        TALUK = 'taluk', 'Taluk Based'
        DISTRICT = 'district', 'Single District'
        MULTI_DISTRICT = 'multi_district', 'Multiple Districts'
        STATE = 'state', 'Single State'
        MULTI_STATE = 'multi_state', 'Multiple States'
        ALL_INDIA = 'all_india', 'All Over India'

    class ApprovalStatusChoices(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PENDING = 'pending', 'Pending Approval'
        RECONSIDERED = 'reconsidered', 'Clarification Requested'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    class TradeChannelChoices(models.TextChoices):
        B2B = 'b2b', 'B2B Supply (Merchant / Wholesale)'
        B2C = 'b2c', 'B2C Retail (Seller / Direct)'
        BOTH = 'both', 'Both B2B & B2C'

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='owned_catalogues',
        null=True,
        blank=True,
    )
    category = models.ForeignKey(
        'categories.CategoryProfile',
        on_delete=models.SET_NULL,
        related_name='catalogues',
        null=True,
        blank=True,
    )

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True, null=True)
    sku = models.CharField(max_length=100, unique=True, blank=True, null=True)
    brand_name = models.CharField(max_length=150, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    key_features = models.JSONField(default=list, blank=True)
    in_box_contents = models.CharField(max_length=255, blank=True, default='')
    warranty_summary = models.CharField(max_length=150, blank=True, default='6 Months Standard Warranty')
    return_policy = models.CharField(max_length=150, blank=True, default='7 Days Replacement')
    country_of_origin = models.CharField(max_length=80, blank=True, default='India')
    certifications = models.CharField(max_length=150, blank=True, default='')
    lead_time_days = models.PositiveIntegerField(default=2)
    sample_available = models.BooleanField(default=False)
    search_tags = models.CharField(max_length=255, blank=True, default='')
    external_source_url = models.URLField(max_length=500, blank=True, default='')
    mapped_from = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='mapped_clones')
    last_synced_at = models.DateTimeField(null=True, blank=True)

    # Tax & Unit Standards
    hsn_sac_code = models.CharField(max_length=20, blank=True, null=True)
    gst_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    unit = models.CharField(
        max_length=50,
        choices=UnitChoices.choices,
        default=UnitChoices.UNIT,
        blank=True,
        null=True,
    )

    # Base Pricing & Order Limits
    mrp_price = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    base_price = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    online_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, help_text="Separate online marketplace selling price (falls back to base_price)")
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, help_text="Internal purchase/cost price for margin & break-even")
    is_tax_inclusive = models.BooleanField(default=True, help_text="True = GST inclusive (POS/B2C), False = GST exclusive (B2B)")
    manufacturer_details = models.CharField(max_length=250, blank=True, default="", help_text="Manufacturer / Packer / Importer name & city (Legal Metrology)")
    default_vendor_name = models.CharField(max_length=160, blank=True, default="", help_text="Optional linked Supplier/Vendor from Party Master")
    min_order_quantity = models.PositiveIntegerField(default=1)
    max_order_quantity = models.PositiveIntegerField(blank=True, null=True)

    # Transport & Geographic Delivery Coverage
    transport_included = models.BooleanField(
        default=True,
        help_text="If False, display '+ Delivery Charges Extra' to buyers.",
    )
    delivery_scope = models.CharField(
        max_length=30,
        choices=DeliveryScopeChoices.choices,
        default=DeliveryScopeChoices.ALL_INDIA,
    )
    delivery_locations = models.JSONField(
        default=list,
        blank=True,
        help_text="List of pincodes, taluks, districts, or states covered by this catalogue.",
    )

    trade_channel = models.CharField(
        max_length=10,
        choices=TradeChannelChoices.choices,
        default=TradeChannelChoices.B2C,
    )
    approval_status = models.CharField(
        max_length=20,
        choices=ApprovalStatusChoices.choices,
        default=ApprovalStatusChoices.DRAFT,
    )
    # Global Catalogue 2.0: POS, Service Tick, Logistics Physics, Legal Metrology & B2B Export
    barcode_gtin = models.CharField(max_length=64, blank=True, default='', db_index=True)
    listing_mode = models.CharField(
        max_length=20,
        choices=[('both', 'POS + Website'), ('pos_only', 'POS Only (Fast Entry)'), ('website_only', 'Website Only')],
        default='both',
    )
    requires_installation_service = models.BooleanField(default=False)
    warranty_months = models.PositiveIntegerField(default=0)
    amc_eligible = models.BooleanField(default=False)
    service_handled_by = models.CharField(
        max_length=20,
        choices=[
            ("SELF", "Self (In-House Team)"),
            ("THIRD_PARTY", "Third Party / Brand"),
            ("NONE", "No Service Needed"),
        ],
        default="SELF",
    )
    service_provider_name = models.CharField(max_length=120, blank=True, default="")
    service_provider_phone = models.CharField(max_length=32, blank=True, default="")
    service_sac_code = models.CharField(max_length=20, blank=True, default="")
    service_category = models.CharField(max_length=100, blank=True, default="")
    weight_grams = models.PositiveIntegerField(default=500)
    length_cm = models.DecimalField(max_digits=7, decimal_places=2, default=10)
    width_cm = models.DecimalField(max_digits=7, decimal_places=2, default=10)
    height_cm = models.DecimalField(max_digits=7, decimal_places=2, default=10)
    is_fragile = models.BooleanField(default=False)
    requires_cold_chain = models.BooleanField(default=False)
    dietary_type = models.CharField(
        max_length=20,
        choices=[('na', 'N/A'), ('veg', 'Veg'), ('non_veg', 'Non-Veg'), ('vegan', 'Vegan')],
        default='na',
    )
    shelf_life_days = models.PositiveIntegerField(blank=True, null=True)
    is_expiry_tracked = models.BooleanField(default=False)
    master_carton_qty = models.PositiveIntegerField(default=1)
    oem_custom_branding = models.BooleanField(default=False)
    payment_terms = models.CharField(max_length=80, blank=True, default='Prepaid / UPI / COD')
    demo_video_url = models.URLField(blank=True, default='')
    model_3d_file = models.FileField(upload_to="catalog_3d/", blank=True, null=True)
    subscription_discount_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug and self.name:
            base_slug = slugify(self.name)[:230] or 'catalogue'
            candidate = base_slug
            counter = 1
            candidate = f"{base_slug}-{uuid.uuid4().hex[:6]}"
            self.slug = candidate

        if not self.sku:
            self.sku = f"CAT-{uuid.uuid4().hex[:8].upper()}"

        super().save(*args, **kwargs)

    @property
    def delivery_charge_label(self) -> str:
        return "Transport Included" if self.transport_included else "+ Delivery Charges Extra"

    def __str__(self):
        return f"{self.name} ({self.sku or self.unit})"