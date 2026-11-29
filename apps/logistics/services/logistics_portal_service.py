from apps.logistics.logistics_partners.models.partner_profile import LogisticsPartnerProfile
from apps.logistics.returns.models.return_profile import LogisticsReturnProfile
from apps.logistics.shipments.models.shipment_profile import ShipmentProfile
from apps.logistics.warehouse_transfers.models.transfer_profile import WarehouseTransferProfile

from django.shortcuts import get_object_or_404
from django.utils import timezone
from apps.marketing_leads.orders.models.order_profile import OrderProfile
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile


class LogisticsPortalService:
    @staticmethod
    def create_shipment_and_notify(order_id: str, partner_id, tracking_number: str):
        partner = LogisticsPartnerProfile.objects.filter(pk=partner_id).first() if partner_id else None
        shipment = ShipmentProfile.objects.create(
            order_id=order_id, partner=partner, tracking_number=tracking_number,
            status="dispatched", shipped_at=timezone.now(),
        )
        order = OrderProfile.objects.filter(order_number=order_id).first()
        if order:
            order.status = "shipped"
            order.save(update_fields=["status"])
            PushNotificationProfile.objects.create(
                user=order.user,
                title=f"Order {order.order_number} Shipped",
                message=f"Tracking #{shipment.tracking_number} via {partner.partner_name if partner else 'Carrier'}.",
            )
        return shipment

    @staticmethod
    def mark_order_delivered(order_id: str):
        order = OrderProfile.objects.filter(order_number=order_id).first()
        if not order:
            return
        order.status = "delivered"
        order.save(update_fields=["status"])
        try:
            from apps.finances.payment_gateways.services.escrow_service import EscrowPaymentService
            from apps.finances.services.finance_portal_service import FinancePortalService
            EscrowPaymentService.release_escrow_to_seller(order.pk)
            reward_pts = max(1, int(float(order.total_amount or 0) * 0.01))
            FinancePortalService.credit_loyalty_points(order.user, reward_pts, f"Delivery Reward for {order.order_number}")
        except Exception:
            pass
        PushNotificationProfile.objects.create(
            user=order.user,
            title=f"Order {order.order_number} Delivered",
            message=f"Your order {order.order_number} is delivered! Escrow settled & loyalty reward credited.",
        )

    @staticmethod
    def create_partner(partner_name: str, tracking_url: str):
        return LogisticsPartnerProfile.objects.create(
            partner_name=partner_name, tracking_url_template=tracking_url or None, is_active=True
        )

    @staticmethod
    def create_transfer(ref: str, src: str, dst: str):
        return WarehouseTransferProfile.objects.create(
            transfer_reference=ref, source_warehouse=src, destination_warehouse=dst, status="initiated"
        )

    @staticmethod
    def create_return(ret_ref: str, shipment_id, pickup_date):
        shipment = get_object_or_404(ShipmentProfile, pk=shipment_id)
        return LogisticsReturnProfile.objects.create(
            return_request_id=ret_ref, shipment=shipment, status="pickup_scheduled", pickup_date=pickup_date
        )


    @staticmethod
    def update_shipment_status(shipment_id, new_status):
        from django.shortcuts import get_object_or_404
        from django.utils import timezone
        from apps.logistics.shipments.models.shipment_profile import ShipmentProfile
        shipment = get_object_or_404(ShipmentProfile, pk=shipment_id)
        if new_status not in {c[0] for c in ShipmentProfile.STATUS_CHOICES}:
            return None
        shipment.status = new_status
        if new_status == "dispatched" and not shipment.shipped_at:
            shipment.shipped_at = timezone.now()
        elif new_status == "delivered":
            shipment.delivered_at = timezone.now()
            LogisticsPortalService.mark_order_delivered(shipment.order_id)
        shipment.save()
        return shipment

    @staticmethod
    def update_transfer_status(transfer_id, new_status):
        from django.shortcuts import get_object_or_404
        from apps.logistics.warehouse_transfers.models.transfer_profile import WarehouseTransferProfile
        trf = get_object_or_404(WarehouseTransferProfile, pk=transfer_id)
        if new_status not in {c[0] for c in WarehouseTransferProfile.TRANSFER_STATUS}:
            return None
        trf.status = new_status
        trf.save(update_fields=["status"])
        return trf

    @staticmethod
    def update_return_status(return_id, new_status):
        from django.shortcuts import get_object_or_404
        from apps.logistics.returns.models.return_profile import LogisticsReturnProfile
        ret = get_object_or_404(LogisticsReturnProfile, pk=return_id)
        if new_status not in {c[0] for c in LogisticsReturnProfile.RETURN_STATUS}:
            return None
        ret.status = new_status
        ret.save(update_fields=["status"])
        order = OrderProfile.objects.filter(order_number=ret.shipment.order_id).first()
        if order:
            PushNotificationProfile.objects.create(
                user=order.user,
                title=f"Return {ret.return_request_id} Update",
                message=f"Return status for Order {order.order_number} updated to {ret.get_status_display()}.",
            )
        return ret
