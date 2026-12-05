from django.db import models
from django.conf import settings


SUB_ROLE_OPTIONS = {
    'merchant': [
        'Raw Material Supplier',
        'Tier-1 / Tier-2 / Tier-3 Component Supplier',
        'Large / Industrial Manufacturer (B2B)',
        'MSME Manufacturer (B2B Bulk)',
        'OEM / ODM (Contract Manufacturer)',
        'White-Label / Private-Label Manufacturer',
        'Job Worker / Toll Manufacturer',
        'Scrap & Recycling Vendor',
        'Merchant Exporter',
        'Importer / National Distributor',
        'Trading House / EMC',
        'SEZ / FTZ Operator',
        'Ship Chandler',
        'Master Franchisee',
        'Super Stockist',
        'Authorized Distributor',
        'Distributor',
        'Sub-Distributor (B2B)',
        'Wholesaler / Cash & Carry',
        'C&F Agent',
        'CSA / Del Credere Agent (DCA)',
    ],
    'seller': [
        'Small / Micro Manufacturer (Direct to C)',
        'Home-preneur / Artisan / Cottage Maker',
        'Local Custom Maker / Boutique / Bakery',
        'Authorized Dealer (Sales + Service)',
        'Sub-Dealer',
        'Franchisee',
        'Retailer / Shopkeeper',
        'Chain Store / Supermarket',
        'Dark Store / Quick-Commerce',
        'Duty-Free / Travel Retail',
        'Vending Machine / Kiosk Operator',
        'D2C Brand Seller',
        'Dropshipper (Zero-Inventory)',
        'Social Reseller',
        'Live-Commerce / Influencer Seller',
        'Field Sales Agent / Affiliate',
        'Refurbisher / Re-commerce Dealer',
        'Surplus / Liquidation Dealer',
        'Parallel Importer',
    ],
    'executive': [
        'Department Employee (Salaried)',
        'Self-Employed Platform Support Associate',
        'Department Head',
        'Field Inspection Officer',
        'Marketing & Onboarding Executive',
        'Logistics & Warehouse Coordinator',
        'Finance Officer',
        'Catalog Moderator',
        'Customer Support Lead',
    ],
    'member': [
        'Individual Consumer (C)',
        'Corporate / Institutional Buyer (HoReCa / Hospital)',
        'Buying Group (GPO)',
        'Government / B2G Buyer',
        'Service Seeker',
    ],
    'superuser': [
        'Platform Owner / Core Admin',
    ],
}

WAY_OF_WORKING_OPTIONS = [
    'B2B Bulk Wholesale',
    'B2C Instant Retail',
    'D2C Direct Brand',
    'Dropshipping / Zero-Inventory',
    'RFQ / Bulk Quote',
    'Enquiry-First Services',
    'Commission / Referral Agency',
    'Subscription / AMC',
    'Import / Export Trade',
    '3PL / Logistics Fulfillment',
]


class RoleUpgradeRequest(models.Model):
    ROLE_CHOICES = [
        ('member', 'Member'),
        ('seller', 'Seller'),
        ('merchant', 'Merchant'),
        ('executive', 'Executive'),
        ('superuser', 'Superuser'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('reconsidered', 'Clarification Requested'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='role_requests')
    requested_role = models.CharField(max_length=50, choices=ROLE_CHOICES)
    sub_roles = models.JSONField(default=list, blank=True)
    ways_of_working = models.JSONField(default=list, blank=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    business_name = models.CharField(max_length=255, blank=True, null=True)
    reason = models.TextField(blank=True, null=True)

    # Optional KYC Fields (can be enforced mandatory later via config)
    gst_number = models.CharField(max_length=50, blank=True, null=True)
    pan_number = models.CharField(max_length=50, blank=True, null=True)
    aadhaar_number = models.CharField(max_length=20, blank=True, null=True)
    udyam_msme_number = models.CharField(max_length=50, blank=True, null=True)
    iec_code = models.CharField(max_length=30, blank=True, null=True)
    fssai_number = models.CharField(max_length=30, blank=True, null=True)
    drug_license_number = models.CharField(max_length=50, blank=True, null=True)
    brand_auth_letter = models.FileField(upload_to='role_requests/kyc/', blank=True, null=True)
    warehouse_fleet_rc = models.CharField(max_length=100, blank=True, null=True)
    cancelled_cheque = models.FileField(upload_to='role_requests/kyc/', blank=True, null=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_remarks = models.TextField(blank=True, null=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_role_requests'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.email} -> {self.requested_role} ({self.status})"


class RoleRequestMessage(models.Model):
    role_request = models.ForeignKey(RoleUpgradeRequest, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='role_request_messages')
    message = models.TextField(blank=True, default='')
    attachment = models.FileField(upload_to='role_requests/attachments/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at', 'id']

    def __str__(self):
        return f"Msg #{self.pk} on Request #{self.role_request_id}"
