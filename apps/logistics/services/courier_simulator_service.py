import os
import uuid

from apps.logistics.logistics_partners.models.partner_profile import LogisticsPartnerProfile
from apps.logistics.services.logistics_portal_service import LogisticsPortalService
from apps.logistics.shipments.models.shipment_profile import ShipmentProfile


class CourierSimulatorService:
    """NimbusPost-compatible courier adapter: uses Demo Simulator unless NIMBUSPOST_API_TOKEN is set."""

    STEP_FLOW = {
        "pending": "dispatched",
        "dispatched": "in_transit",
        "in_transit": "delivered",
    }

    @staticmethod
    def is_live_configured() -> bool:
        return bool(os.environ.get("NIMBUSPOST_API_TOKEN", "").strip())

    @staticmethod
    def generate_demo_awb(order_id: str, partner_name: str = "Delhivery [Demo]") -> ShipmentProfile:
        carrier_label = (partner_name or "Delhivery [Demo]").strip()
        partner, _ = LogisticsPartnerProfile.objects.get_or_create(
            partner_name=carrier_label, defaults={"is_active": True},
        )
        awb = f"AWB-DEMO-{uuid.uuid4().hex[:8].upper()}"
        return LogisticsPortalService.create_shipment_and_notify(order_id, partner.pk, awb)

    @staticmethod
    def advance_shipment_step(shipment_id):
        shipment = ShipmentProfile.objects.filter(pk=shipment_id).first()
        if not shipment:
            return None
        next_status = CourierSimulatorService.STEP_FLOW.get(shipment.status)
        if not next_status:
            return None
        return LogisticsPortalService.update_shipment_status(shipment.pk, next_status)
