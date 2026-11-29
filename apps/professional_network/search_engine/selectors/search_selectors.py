from django.db.models import Q
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile


class ProfessionalSearchSelector:
    @staticmethod
    def get_available_top(limit=10):
        return ProfessionalProfile.objects.filter(availability__is_available=True, availability__is_on_leave=False)[:limit]

    @staticmethod
    def search_available(query='', location=''):
        profiles = ProfessionalProfile.objects.filter(availability__is_available=True, availability__is_on_leave=False)
        if query:
            profiles = profiles.filter(
                Q(skill_title__icontains=query) | Q(description__icontains=query) | Q(hsn_service_code__icontains=query)
            )
        if location:
            profiles = profiles.filter(Q(city__icontains=location) | Q(pincode__icontains=location))
        return profiles
