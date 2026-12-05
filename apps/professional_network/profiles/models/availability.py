from django.conf import settings
from django.db import models
from .skill_profile import ProfessionalProfile


class ProviderAvailability(models.Model):
    APPROVAL_CHOICES = [
        ('pending', 'Pending Superuser Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    profile = models.OneToOneField(ProfessionalProfile, on_delete=models.CASCADE, related_name='availability')
    is_available = models.BooleanField(default=True)
    is_on_leave = models.BooleanField(default=False)
    working_hours = models.CharField(max_length=100, default="9:00 AM - 6:00 PM")
    break_hours = models.CharField(max_length=100, blank=True, default="")
    weekly_off_days = models.CharField(max_length=120, blank=True, default="Sunday")
    leave_from = models.DateField(blank=True, null=True)
    leave_to = models.DateField(blank=True, null=True)
    leave_reason = models.CharField(max_length=255, blank=True, default="")
    holiday_list = models.JSONField(default=list, blank=True)
    cutoff_time = models.CharField(max_length=60, blank=True, default="")
    slot_duration_mins = models.PositiveIntegerField(default=60)
    is_emergency_24x7 = models.BooleanField(default=False)
    auto_reply_notice = models.TextField(blank=True, default="")

    approval_status = models.CharField(max_length=20, choices=APPROVAL_CHOICES, default='approved')
    admin_remarks = models.TextField(blank=True, default="")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_availabilities',
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        status = "On Leave" if self.is_on_leave else ("Available" if self.is_available else "Busy")
        return f"{self.profile.skill_title} - {status} ({self.approval_status})"
