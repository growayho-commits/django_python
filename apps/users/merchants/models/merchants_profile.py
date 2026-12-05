from django.conf import settings
from django.db import models


class MerchantProfile(models.Model):
    MERCHANT_TYPES = (
        ('distributor', 'Distributor'),
        ('sub_distributor', 'Sub-Distributor (B2B)'),
        ('authorized_distributor', 'Authorized Distributor'),
        ('super_stockist', 'Super Stockist'),
        ('master_franchisee', 'Master Franchisee'),
        ('wholesaler', 'Wholesaler / Cash & Carry'),
        ('cnf_agent', 'C&F Agent'),
        ('csa_agent', 'CSA (Consignment Sales Agent)'),
        ('del_credere_agent', 'Del Credere Agent (DCA)'),
        ('large_manufacturer', 'Large / Industrial Manufacturer (B2B)'),
        ('msme_b2b_manufacturer', 'MSME Manufacturer (B2B Bulk)'),
        ('oem_odm', 'OEM / ODM (Contract Manufacturer)'),
        ('white_label', 'White-Label / Private-Label Maker'),
        ('job_worker', 'Job Worker / Toll Manufacturer'),
        ('raw_material_vendor', 'Raw Material / Component Vendor'),
        ('scrap_recycler', 'Scrap & Recycling Vendor'),
        ('exporter', 'Merchant Exporter'),
        ('importer', 'Importer / National Distributor'),
        ('trading_house', 'Trading House / EMC'),
        ('sez_ftz_operator', 'SEZ / FTZ Operator'),
        ('ship_chandler', 'Ship Chandler'),
        ('retail_merchant', 'Retail Merchant (Legacy)'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='merchants_profile',
    )
    assigned_executive = models.ForeignKey(
        'executives.ExecutiveProfile',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='assigned_merchants',
    )
    business_name = models.CharField(max_length=255, blank=True, default='')
    merchant_type = models.CharField(max_length=50, choices=MERCHANT_TYPES, default='distributor')
    ways_of_working = models.JSONField(default=list, blank=True)
    gstin = models.CharField(max_length=15, unique=True, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.business_name and self.user_id:
            self.business_name = f"Merchant-{self.user_id}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.business_name} ({self.get_merchant_type_display()})"
