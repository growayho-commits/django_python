from apps.professional_network.profiles.models.availability import ProviderAvailability
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile


class ProfessionalProfileService:
    @staticmethod
    def create_profile_with_availability(user, skill_title, hsn_service_code, description, experience_years, city, pincode, working_hours):
        profile = ProfessionalProfile.objects.create(
            user=user,
            skill_title=skill_title,
            hsn_service_code=hsn_service_code,
            description=description,
            experience_years=experience_years,
            city=city,
            pincode=pincode,
        )
        ProviderAvailability.objects.create(
            profile=profile,
            working_hours=working_hours,
            is_available=True,
            is_on_leave=False,
        )
        return profile
