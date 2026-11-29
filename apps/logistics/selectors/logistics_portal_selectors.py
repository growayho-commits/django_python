from apps.logistics.logistics_partners.models.partner_profile import LogisticsPartnerProfile
from apps.logistics.returns.models.return_profile import LogisticsReturnProfile
from apps.logistics.shipments.models.shipment_profile import ShipmentProfile
from apps.logistics.warehouse_transfers.models.transfer_profile import WarehouseTransferProfile

from django.db.models import Q
from apps.marketing_leads.orders.models.order_profile import OrderProfile


class LogisticsPortalSelector:
    @staticmethod
    def is_logistics_executive(user) -> bool:
        try:
            from apps.users.executives.models.executive_profile import ExecutiveProfile
            ep = ExecutiveProfile.objects.filter(user=user).first()
            return "logistics" in set(getattr(ep, "assigned_activities", []) or [])
        except Exception:
            return False

    @staticmethod
    def get_dashboard_data(user, is_admin: bool, can_manage: bool, track_query: str):
        tracked_shipment = (
            ShipmentProfile.objects.select_related("partner")
            .filter(Q(tracking_number__iexact=track_query) | Q(order_id__iexact=track_query))
            .first()
            if track_query else None
        )
        if is_admin:
            shipments = ShipmentProfile.objects.select_related("partner").order_by("-created_at")[:50]
            orders = OrderProfile.objects.order_by("-created_at")[:50]
        elif can_manage:
            own_nums = list(OrderProfile.objects.filter(Q(user=user) | Q(items__catalogue__owner=user)).values_list("order_number", flat=True).distinct())
            shipments = ShipmentProfile.objects.select_related("partner").filter(order_id__in=own_nums).order_by("-created_at")
            orders = OrderProfile.objects.filter(order_number__in=own_nums).order_by("-created_at")
        else:
            own_nums = list(OrderProfile.objects.filter(user=user).values_list("order_number", flat=True))
            shipments = ShipmentProfile.objects.select_related("partner").filter(order_id__in=own_nums).order_by("-created_at")
            orders = []
        partners = LogisticsPartnerProfile.objects.filter(is_active=True).order_by("partner_name")
        return tracked_shipment, shipments, orders, partners

    @staticmethod
    def get_transfers():
        return WarehouseTransferProfile.objects.order_by("-created_at")[:50]

    @staticmethod
    def get_returns_and_shipments():
        return (
            LogisticsReturnProfile.objects.select_related("shipment").order_by("-created_at")[:50],
            ShipmentProfile.objects.order_by("-created_at")[:50],
        )
