from django.conf import settings
from django.db import models


class BusinessProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='business_profile')
    company_name = models.CharField(max_length=200)
    business_type = models.CharField(max_length=100, blank=True, null=True, help_text="Sole Proprietorship, Pvt Ltd, etc.")

    # Optional KYC Fields (can be enforced per business_type via config later)
    gst_number = models.CharField(max_length=50, unique=True, blank=True, null=True)
    pan_number = models.CharField(max_length=50, blank=True, null=True)
    aadhaar_number = models.CharField(max_length=20, blank=True, null=True)
    udyam_msme_number = models.CharField(max_length=50, blank=True, null=True)
    iec_code = models.CharField(max_length=30, blank=True, null=True, help_text="Import Export Code (Optional)")
    fssai_number = models.CharField(max_length=30, blank=True, null=True)
    drug_license_number = models.CharField(max_length=50, blank=True, null=True)
    brand_auth_letter = models.FileField(upload_to='kyc/auth_letters/', blank=True, null=True)
    warehouse_fleet_rc = models.CharField(max_length=100, blank=True, null=True)
    cancelled_cheque = models.FileField(upload_to='kyc/cheques/', blank=True, null=True)
    ways_of_working = models.JSONField(default=list, blank=True)

    business_address = models.TextField()
    business_city = models.CharField(max_length=100)
    business_state = models.CharField(max_length=100)
    business_pincode = models.CharField(max_length=10)

    business_email = models.EmailField(blank=True, null=True)
    business_phone = models.CharField(max_length=15, blank=True, null=True)

    is_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Business: {self.company_name} (Owner: {self.user.email})"



class BusinessSchedule(models.Model):
    APPROVAL_CHOICES = [
        ('pending', 'Pending Superuser Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='business_schedule')
    is_open = models.BooleanField(default=True)
    is_on_leave = models.BooleanField(default=False)
    working_hours = models.CharField(max_length=100, default="9:00 AM - 8:00 PM")
    break_hours = models.CharField(max_length=100, blank=True, default="")
    weekly_off_days = models.CharField(max_length=120, blank=True, default="Sunday")
    leave_from = models.DateField(blank=True, null=True)
    leave_to = models.DateField(blank=True, null=True)
    leave_reason = models.CharField(max_length=255, blank=True, default="")
    holiday_list = models.JSONField(default=list, blank=True)
    dispatch_cutoff_time = models.CharField(max_length=60, blank=True, default="")
    is_emergency_24x7 = models.BooleanField(default=False)
    auto_reply_notice = models.TextField(blank=True, default="")

    approval_status = models.CharField(max_length=20, choices=APPROVAL_CHOICES, default='pending')
    admin_remarks = models.TextField(blank=True, default="")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_business_schedules',
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Schedule: {self.user.email} ({self.approval_status})"
