from django.utils.text import slugify
from django.conf import settings
from django.db import models


class SellerProfile(models.Model):
    SELLER_TYPES = (
        ('authorized_dealer', 'Authorized Dealer (Sales + Service)'),
        ('sub_dealer', 'Sub-Dealer'),
        ('franchisee', 'Franchisee'),
        ('retailer', 'Retailer / Shopkeeper'),
        ('chain_store', 'Chain Store / Supermarket'),
        ('dark_store', 'Dark Store / Quick-Commerce'),
        ('duty_free', 'Duty-Free / Travel Retail'),
        ('vending_kiosk', 'Vending Machine / Kiosk Operator'),
        ('small_manufacturer_c', 'Small / Micro Manufacturer (Direct to C)'),
        ('home_preneur', 'Home-preneur / Artisan / Cottage Maker'),
        ('local_custom_maker', 'Local Custom Maker / Boutique / Bakery'),
        ('d2c_brand', 'D2C Brand Seller'),
        ('dropshipper', 'Dropshipper (Zero-Inventory)'),
        ('social_reseller', 'Social Reseller'),
        ('live_commerce', 'Live-Commerce / Influencer Seller'),
        ('field_sales_agent', 'Field Sales Agent / Affiliate'),
        ('refurbisher', 'Refurbisher / Re-commerce Dealer'),
        ('surplus_liquidation', 'Surplus / Liquidation Dealer'),
        ('parallel_importer', 'Parallel Importer'),
        ('dealer', 'Dealer (Legacy)'),
        ('wholesaler', 'Wholesaler (Legacy)'),
        ('manufacturer', 'Manufacturer (Legacy)'),
    )

    TAX_MODES = (
        ('unregistered_enrolment', 'Without GST (Intra-State Enrolment ID)'),
        ('composition', 'Composition Scheme (Intra-State)'),
        ('regular_gstin', 'Regular GSTIN (All-India)'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='seller_profile',
    )
    assigned_executive = models.ForeignKey(
        'executives.ExecutiveProfile',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='assigned_sellers',
    )
    store_name = models.CharField(max_length=255, blank=True, default='')
    store_slug = models.SlugField(max_length=120, unique=True, blank=True, null=True)
    seller_type = models.CharField(max_length=50, choices=SELLER_TYPES, default='retailer')
    ways_of_working = models.JSONField(default=list, blank=True)
    tax_mode = models.CharField(max_length=30, choices=TAX_MODES, default='unregistered_enrolment', blank=True)
    gst_enrolment_id = models.CharField(max_length=30, blank=True, null=True)
    gstin = models.CharField(max_length=15, unique=True, blank=True, null=True)
    upi_id = models.CharField(max_length=100, blank=True, default='')
    virtual_upi_id = models.CharField(max_length=120, blank=True, default='')
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.store_name and self.user_id:
            self.store_name = f"Store-{self.user_id}"
        res = {"admin","api","static","media","portal","login","register","logout","brovex","groway"}
        if not self.store_slug:
            base = slugify(self.store_name or f"store-{self.user_id}") or f"store-{self.user_id}"
            self.store_slug = f"{base}-{self.user_id}" if (base in res or SellerProfile.objects.filter(store_slug=base).exclude(pk=self.pk).exists()) else base
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.store_name} ({self.get_seller_type_display()})"
