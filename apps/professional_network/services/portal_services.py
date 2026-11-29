from django.shortcuts import get_object_or_404
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile
from apps.professional_network.enquiries.models.enquiry import SkillEnquiry
from apps.professional_network.profiles.models.availability import ProviderAvailability
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
from apps.professional_network.ratings.models.review import SkillRating
from apps.professional_network.service_categries.models.service_categries_model import ServiceCategory


class ServicePortalService:
    @staticmethod
    def send_enquiry(user, prof, msg):
        enq = SkillEnquiry.objects.create(sender=user, provider_profile=prof, message=msg)
        if prof.user_id != user.id:
            PushNotificationProfile.objects.create(
                user=prof.user,
                title=f"New Service Enquiry: {prof.skill_title}",
                message=f"{user.email}: {msg[:180]}",
            )
        return enq

    @staticmethod
    def submit_rating(user, prof, enquiry_id, stars, feedback):
        enq = SkillEnquiry.objects.filter(pk=enquiry_id, sender=user, provider_profile=prof).first()
        if enq and not hasattr(enq, "rating"):
            return SkillRating.objects.create(
                enquiry=enq, customer=user, provider_profile=prof, stars=max(1, min(5, int(stars or 5))), feedback=feedback
            )
        return None

    @staticmethod
    def create_service_profile(user, category_id, skill_title, hsn_code, description, exp_years, starting_fee, city, pincode, scope, locs, auto_approve):
        cat = ServiceCategory.objects.filter(pk=category_id).first() if category_id else None
        prof = ProfessionalProfile.objects.create(
            user=user, service_category=cat, skill_title=skill_title, hsn_service_code=hsn_code,
            description=description, experience_years=exp_years, starting_fee=starting_fee,
            city=city, pincode=pincode, delivery_scope=scope, delivery_locations=locs,
            approval_status="approved" if auto_approve else "pending", is_verified=auto_approve,
        )
        ProviderAvailability.objects.get_or_create(profile=prof)
        return prof

    @staticmethod
    def toggle_availability(user, profile_id, is_available, is_on_leave, working_hours):
        prof = get_object_or_404(ProfessionalProfile, pk=profile_id, user=user)
        avail, _ = ProviderAvailability.objects.get_or_create(profile=prof)
        avail.is_available = is_available
        avail.is_on_leave = is_on_leave
        if working_hours:
            avail.working_hours = working_hours
        avail.save()
        return avail

    @staticmethod
    def moderate_service(profile_id, new_status):
        prof = get_object_or_404(ProfessionalProfile, pk=profile_id)
        prof.approval_status = new_status
        prof.is_verified = (new_status == "approved")
        prof.save(update_fields=["approval_status", "is_verified"])
        PushNotificationProfile.objects.create(
            user=prof.user,
            title=f"Service Profile {new_status.title()}",
            message=f"Your service '{prof.skill_title}' has been {new_status}.",
        )
        return prof
