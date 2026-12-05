from django.conf import settings
from django.db import models


class SellerProfile(models.Model):
    SELLER_TYPES = (
        ('manufacturer', 'Manufacturer'),
        ('dealer', 'Dealer'),
        ('wholesaler', 'Wholesaler'),
        ('authorized_dealer', 'Authorized Dealer (Sales + Service)'),
        ('sub_dealer', 'Sub-Dealer'),
        ('sub_stockist', 'Sub-Stockist'),
        ('franchisee', 'Franchisee'),
        ('retailer', 'Retailer / Local Shop'),
        ('chain_store', 'Chain Store / Supermarket'),
        ('dark_store', 'Dark Store / Quick-Commerce'),
        ('duty_free', 'Duty-Free / Travel Retail'),
        ('vending_kiosk', 'Vending Machine / Kiosk Operator'),
        ('d2c_brand', 'D2C Brand Seller'),
        ('dropshipper', 'Dropshipper'),
        ('social_reseller', 'Social Reseller'),
        ('live_commerce', 'Live-Commerce / Influencer Seller'),
        ('field_sales_agent', 'Field Sales Agent / Affiliate'),
        ('refurbisher', 'Refurbisher / Re-commerce Dealer'),
        ('surplus_liquidation', 'Surplus / Liquidation Dealer'),
        ('parallel_importer', 'Parallel Importer'),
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
    seller_type = models.CharField(max_length=50, choices=SELLER_TYPES, default='wholesaler')
    ways_of_working = models.JSONField(default=list, blank=True)
    gstin = models.CharField(max_length=15, unique=True, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.store_name and self.user_id:
            self.store_name = f"Store-{self.user_id}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.store_name} ({self.get_seller_type_display()})"
