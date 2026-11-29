from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.marketing_leads.customer_leads.models.lead_profile import CustomerLeadProfile


class LeadPortalSelector:
    @staticmethod
    def is_marketing_executive(user) -> bool:
        try:
            from apps.users.executives.models.executive_profile import ExecutiveProfile
            ep = ExecutiveProfile.objects.filter(user=user).first()
            return bool(ep and "market" in (getattr(ep, "department", "") or "").lower())
        except Exception:
            return False

    @staticmethod
    def get_catalogue_by_id(catalogue_id):
        return CoreCatalogProfile.objects.filter(pk=catalogue_id).first() if catalogue_id else None

    @staticmethod
    def get_my_rfqs(user):
        return CustomerLeadProfile.objects.filter(user=user).select_related("catalogue").order_by("-created_at")

    @staticmethod
    def get_incoming_leads(user, can_manage_all: bool):
        if can_manage_all:
            return CustomerLeadProfile.objects.select_related("catalogue").order_by("-created_at")
        return CustomerLeadProfile.objects.filter(catalogue__owner=user).select_related("catalogue").order_by("-created_at")

    @staticmethod
    def get_approved_catalogues():
        return CoreCatalogProfile.objects.filter(approval_status="approved", is_active=True).order_by("name")

    @staticmethod
    def get_all_leads():
        return CustomerLeadProfile.objects.all()
