from django.db import models


class AdsCampaignProfile(models.Model):
    CAMPAIGN_TYPES = [
        ('social_media', 'Social Media'),
        ('search_engine', 'Search Engine'),
        ('banner', 'Banner Ad'),
        ('email', 'Email Campaign'),
        ('sponsored_catalogue', 'Sponsored Catalogue'),
        ('sponsored_service', 'Sponsored Service'),
    ]

    campaign_name = models.CharField(max_length=255, unique=True)
    campaign_type = models.CharField(max_length=50, choices=CAMPAIGN_TYPES, default='banner')
    headline = models.CharField(max_length=200, blank=True, default='')
    subtitle = models.CharField(max_length=300, blank=True, default='')
    badge_text = models.CharField(max_length=40, blank=True, default='SPONSORED')
    cta_text = models.CharField(max_length=50, blank=True, default='Explore Now')
    target_url = models.CharField(max_length=300, blank=True, default='')
    banner_image_url = models.CharField(max_length=300, blank=True, default='')
    promoted_catalogue = models.ForeignKey(
        'core_catalogs.CoreCatalogProfile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ad_campaigns',
    )
    promoted_service = models.ForeignKey(
        'profiles.ProfessionalProfile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ad_campaigns',
    )
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    impressions = models.PositiveIntegerField(default=0)
    clicks = models.PositiveIntegerField(default=0)
    conversions = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    start_date = models.DateField()
    end_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.campaign_name} ({self.get_campaign_type_display()})"
