from datetime import timedelta
from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.utils import timezone
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.finances.payment_gateways.models.gateway_profile import EscrowTransaction
from apps.marketing_leads.orders.models.order_profile import OrderItem, OrderProfile
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
from apps.systems.audits.models.audit_profile import AuditLogProfile
from apps.systems.integrations.models.integration_profile import IntegrationProfile
from apps.users.superusers.models.role_upgrade_request import RoleUpgradeRequest


class SystemsPortalSelector:
    @staticmethod
    def is_systems_executive(user) -> bool:
        try:
            from apps.users.executives.models.executive_profile import ExecutiveProfile
            ep = ExecutiveProfile.objects.filter(user=user).first()
            return "systems" in set(getattr(ep, "assigned_activities", []) or [])
        except Exception:
            return False

    @staticmethod
    def get_command_center_metrics():
        last_30 = timezone.now() - timedelta(days=30)
        User = get_user_model()
        metrics = {
            "total_users": User.objects.count(),
            "approved_catalogues": CoreCatalogProfile.objects.filter(approval_status="approved").count(),
            "approved_services": ProfessionalProfile.objects.filter(approval_status="approved").count(),
            "total_orders": OrderProfile.objects.count(),
            "total_revenue": OrderProfile.objects.aggregate(s=Sum("total_amount"))["s"] or 0,
            "escrow_held": EscrowTransaction.objects.filter(escrow_status="held").aggregate(s=Sum("amount"))["s"] or 0,
            "pending_catalogues": CoreCatalogProfile.objects.filter(approval_status="pending").count(),
            "pending_services": ProfessionalProfile.objects.filter(approval_status="pending").count(),
            "pending_roles": RoleUpgradeRequest.objects.filter(status="pending").count(),
            "high_value_orders": OrderProfile.objects.filter(total_amount__gte=50000).count(),
            "audit_count": AuditLogProfile.objects.count(),
        }
        top_items = (
            OrderItem.objects.filter(catalogue__isnull=False, order__created_at__gte=last_30)
            .values("catalogue__name", "catalogue__sku")
            .annotate(units_sold=Sum("quantity"), order_count=Count("order", distinct=True))
            .order_by("-units_sold")[:10]
        )
        audit_logs = AuditLogProfile.objects.select_related("user").order_by("-created_at")[:25]
        integrations = IntegrationProfile.objects.order_by("-created_at")
        return metrics, top_items, audit_logs, integrations

    @staticmethod
    def get_external_feed_items():
        return (
            CoreCatalogProfile.objects.filter(approval_status="approved", is_active=True)[:100],
            ProfessionalProfile.objects.filter(approval_status="approved")[:100],
        )
