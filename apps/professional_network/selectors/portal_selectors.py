from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404
from apps.professional_network.enquiries.models.enquiry import SkillEnquiry
from apps.professional_network.models.service_request import ServiceRequest
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
from apps.professional_network.service_categries.models.service_categries_model import ServiceCategory


class ServicePortalSelector:
    @staticmethod
    def is_network_executive(user) -> bool:
        try:
            from apps.users.executives.models.executive_profile import ExecutiveProfile
            ep = ExecutiveProfile.objects.filter(user=user).first()
            return "professional_network" in set(getattr(ep, "assigned_activities", []) or [])
        except Exception:
            return False

    @staticmethod
    def all_profiles():
        return ProfessionalProfile.objects.all()

    @staticmethod
    def get_service_requests_for_user(user):
        if user.is_staff or user.is_superuser:
            return ServiceRequest.objects.all()
        return ServiceRequest.objects.filter(client=user) | ServiceRequest.objects.filter(professional__user=user)

    @staticmethod
    def get_approved_profiles():
        return ProfessionalProfile.objects.filter(approval_status="approved").select_related("user", "service_category", "availability")

    @staticmethod
    def get_active_service_categories():
        return ServiceCategory.objects.filter(is_active=True).order_by("name")

    @staticmethod
    def get_profile_detail(pk):
        return get_object_or_404(ProfessionalProfile.objects.select_related("user", "service_category", "availability"), pk=pk)

    @staticmethod
    def get_unrated_enquiries(user, prof):
        return SkillEnquiry.objects.filter(sender=user, provider_profile=prof).filter(rating__isnull=True).order_by("-created_at")

    @staticmethod
    def get_workspace_data(user, can_approve: bool):
        if getattr(user, "is_superuser", False):
            # Shared company view: all Superuser partners see the same company Services & Enquiries
            my_services = ProfessionalProfile.objects.filter(user__is_superuser=True).select_related("availability", "service_category").order_by("-created_at")
            received_enquiries = SkillEnquiry.objects.filter(provider_profile__user__is_superuser=True).select_related("sender", "provider_profile").order_by("-created_at")
        else:
            my_services = ProfessionalProfile.objects.filter(user=user).select_related("availability", "service_category").order_by("-created_at")
            received_enquiries = SkillEnquiry.objects.filter(provider_profile__user=user).select_related("sender", "provider_profile").order_by("-created_at")
        all_services = ProfessionalProfile.objects.select_related("user", "service_category", "availability").order_by("-created_at") if can_approve else []
        return my_services, received_enquiries, all_services

    @staticmethod
    def get_buyer_enquiries_for_provider(user, prof):
        if not user or not user.is_authenticated:
            return []
        return SkillEnquiry.objects.filter(sender=user, provider_profile=prof).order_by("-created_at")

    @staticmethod
    def search_approved_profiles(search_query=""):
        qs = ServicePortalSelector.get_approved_profiles()
        if search_query:
            qs = qs.filter(
                Q(skill_title__icontains=search_query) | Q(description__icontains=search_query)
                | Q(service_category__name__icontains=search_query) | Q(city__icontains=search_query)
            )
        return qs.order_by("-id")
