import uuid

from django.db import transaction

from apps.marketing_leads.carts.services.cart_summary_service import CartSummaryService
from apps.marketing_leads.checkout_flows.models.checkout_profile import CheckoutProfile
from apps.marketing_leads.orders.models.order_profile import OrderItem, OrderProfile
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile


class CartCheckoutService:
    @staticmethod
    def build_cart_summary(request):
        return CartSummaryService.build_cart_summary(request)

    @staticmethod
    def sync_db_cart(user, summary):
        return CartSummaryService.sync_db_cart(user, summary)

    @staticmethod
    @transaction.atomic
    def place_order_from_cart(request, shipping_address, billing_address, payment_method="cod"):
        summary = CartSummaryService.build_cart_summary(request)
        if not summary["items"]:
            raise ValueError("Your cart is empty.")

        user = request.user
        cart = CartSummaryService.sync_db_cart(user, summary)

        CheckoutProfile.objects.create(
            user=user,
            cart_id=str(cart.id),
            status="completed",
            shipping_address=shipping_address,
            payment_method=payment_method,
            total_amount=summary["final_total"],
        )

        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        coupon = summary["applied_coupon"]
        order = OrderProfile.objects.create(
            user=user,
            order_number=order_number,
            status="pending",
            coupon_code=coupon.code if coupon else "",
            discount_amount=summary["discount_amount"],
            payment_method=payment_method,
            total_amount=summary["final_total"],
            shipping_address=shipping_address,
            billing_address=billing_address or shipping_address,
        )

        notified_owners = set()
        for item in summary["items"]:
            catalogue = item["catalogue"]
            OrderItem.objects.create(
                order=order,
                catalogue=catalogue,
                product_id=catalogue.sku,
                variant_label=item["variant_label"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                subtotal=item["line_total"],
            )
            if catalogue.owner and catalogue.owner_id != user.id and catalogue.owner_id not in notified_owners:
                PushNotificationProfile.objects.create(
                    user=catalogue.owner,
                    title=f"New Order {order.order_number}",
                    message=f"You received a new order for '{catalogue.name}' (Total: INR {order.total_amount}).",
                )
                notified_owners.add(catalogue.owner_id)

        PushNotificationProfile.objects.create(
            user=user,
            title=f"Order {order.order_number} Placed",
            message=f"Your order {order.order_number} for INR {order.total_amount} has been placed successfully.",
        )

        cart.items.all().delete()
        request.session.pop("hm_cart", None)
        request.session.pop("hm_coupon", None)
        request.session.modified = True
        return order
