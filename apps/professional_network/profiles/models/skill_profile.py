from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

SERVICE_SCOPE_CHOICES = [
    ('online', 'Online / Remote Service'),
    ('pincode', 'Specific Pincode(s)'),
    ('taluk', 'Specific Taluk(s)'),
    ('district', 'Specific District(s)'),
    ('state', 'Specific State(s)'),
    ('all_india', 'All India'),
    ('worldwide', 'Worldwide'),
]


class ProfessionalProfile(models.Model):
    APPROVAL_STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('pending', 'Pending Approval'),
        ('reconsidered', 'Clarification Requested'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='professional_skills')
    service_category = models.ForeignKey(
        'service_categries.ServiceCategory',
        on_delete=models.SET_NULL,
        related_name='provider_profiles',
        null=True,
        blank=True,
    )
    image_url = models.CharField(max_length=500, blank=True, default='')
    service_mode = models.CharField(max_length=40, blank=True, default="on_site")
    price_unit = models.CharField(max_length=40, blank=True, default="per_visit")
    get_best_quote = models.BooleanField(default=False)
    gst_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=18)
    is_tax_inclusive = models.BooleanField(default=False)
    visiting_charge = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    turnaround_time = models.CharField(max_length=120, blank=True, default="")
    working_hours = models.CharField(max_length=120, blank=True, default="")
    whats_included = models.TextField(blank=True, default="")
    whats_excluded = models.TextField(blank=True, default="")
    demo_video_url = models.URLField(max_length=500, blank=True, default="")
    skill_title = models.CharField(max_length=150)
    hsn_service_code = models.CharField(max_length=50, blank=True, null=True)
    description = models.TextField()
    experience_years = models.PositiveIntegerField(default=0)
    starting_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    city = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    delivery_scope = models.CharField(
        max_length=30,
        choices=SERVICE_SCOPE_CHOICES,
        default='district',
    )
    delivery_locations = models.JSONField(default=list, blank=True)
    approval_status = models.CharField(
        max_length=20,
        choices=APPROVAL_STATUS_CHOICES,
        default='pending',
    )
    service_inclusions = models.JSONField(default=list, blank=True)
    service_exclusions = models.JSONField(default=list, blank=True)
    service_packages = models.JSONField(default=list, blank=True)
    service_warranty = models.CharField(max_length=120, blank=True, default='30-Day Service Warranty')
    response_sla = models.CharField(max_length=80, blank=True, default='Replies within 15 mins')
    is_verified = models.BooleanField(default=False)
    is_brand_authorized = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.skill_title} ({self.approval_status})"


class ProfessionalMedia(models.Model):
    MEDIA_TYPES = (
        ('image', 'Photo'),
        ('video', '1-Min Video/Reel'),
    )
    profile = models.ForeignKey(ProfessionalProfile, on_delete=models.CASCADE, related_name='galleries')
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES)
    file = models.FileField(upload_to='professionals/media/')
    caption = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class ProfessionalStory(models.Model):
    profile = models.ForeignKey(ProfessionalProfile, on_delete=models.CASCADE, related_name='stories')
    title = models.CharField(max_length=200)
    content = models.TextField()
    cover_image = models.ImageField(upload_to='professionals/stories/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.pk and self.profile.stories.count() >= 10:
            raise ValueError("Story limit reached! Maximum 10 stories allowed.")
        super().save(*args, **kwargs)


class ProfessionalEvent(models.Model):
    profile = models.ForeignKey(ProfessionalProfile, on_delete=models.CASCADE, related_name='events')
    event_name = models.CharField(max_length=200)
    description = models.TextField()
    event_date = models.DateTimeField()
    location = models.CharField(max_length=255)
    banner = models.ImageField(upload_to='professionals/events/', null=True, blank=True)
    is_active = models.BooleanField(default=True)