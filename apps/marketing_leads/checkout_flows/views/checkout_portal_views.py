import json
import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.finances.payment_gateways.models.gateway_profile import EscrowTransaction
from apps.finances.payment_gateways.services.razorpay_service import RazorpayGatewayService
from apps.marketing_leads.carts.services.cart_service import CartCheckoutService
from apps.marketing_leads.checkout_flows.selectors.portal_selectors import CheckoutPortalSelector


@login_required
def checkout_portal_view(request):
    """Checkout page with address confirmation, payment method selection, and order placement."""
    summary = CartCheckoutService.build_cart_summary(request)
    if not summary["items"]:
        messages.warning(request, "Your cart is empty. Add catalogues before checking out.")
        return redirect("catalogs:core_catalogs:catalogue_marketplace")

    default_addr = CheckoutPortalSelector.get_default_address(request.user)
    prefill_address = ""
    if default_addr:
        parts = [
            default_addr.address_line_1, default_addr.address_line_2,
            default_addr.city, default_addr.district, default_addr.state, default_addr.pincode,
        ]
        prefill_address = ", ".join(p for p in parts if p)

    if request.method == "POST":
        shipping_address = request.POST.get("shipping_address", "").strip()
        billing_address = request.POST.get("billing_address", "").strip() or shipping_address
        payment_method = request.POST.get("payment_method", "cod").strip()

        if not shipping_address:
            messages.error(request, "Please enter a shipping address.")
        else:
            try:
                order = CartCheckoutService.place_order_from_cart(
                    request=request, shipping_address=shipping_address,
                    billing_address=billing_address, payment_method=payment_method,
                )
                messages.success(request, f"Order {order.order_number} placed successfully!")
                return redirect("marketing_leads:orders:order_detail", pk=order.pk)
            except ValueError as exc:
                messages.error(request, str(exc))

    return render(request, "checkout_flows/checkout_portal.html", {
        "summary": summary,
        "prefill_address": prefill_address,
        "razorpay_enabled": RazorpayGatewayService.is_configured(),
    })


@login_required
@require_POST
def razorpay_create_order_api(request):
    summary = CartCheckoutService.build_cart_summary(request)
    if not summary["items"]:
        return JsonResponse({"error": "Your cart is empty."}, status=400)
    try:
        rzp = RazorpayGatewayService.create_order(summary["final_total"], f"HM-{uuid.uuid4().hex[:8].upper()}")
        return JsonResponse({"status": "ok", **rzp})
    except Exception as exc:
        return JsonResponse({"error": str(exc)}, status=400)


@login_required
@require_POST
def razorpay_verify_payment_api(request):
    try:
        body = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"error": "Invalid payload."}, status=400)

    if not RazorpayGatewayService.verify_signature(
        body.get("razorpay_order_id", ""),
        body.get("razorpay_payment_id", ""),
        body.get("razorpay_signature", ""),
    ):
        return JsonResponse({"error": "Payment signature verification failed."}, status=400)

    shipping = (body.get("shipping_address") or "").strip()
    billing = (body.get("billing_address") or "").strip() or shipping
    if not shipping:
        return JsonResponse({"error": "Shipping address is required."}, status=400)

    order = CartCheckoutService.place_order_from_cart(
        request=request, shipping_address=shipping, billing_address=billing, payment_method="razorpay",
    )
    EscrowTransaction.objects.filter(order=order).update(
        gateway_name="Razorpay", gateway_reference=body.get("razorpay_payment_id", ""),
    )
    return JsonResponse({
        "status": "ok",
        "redirect_url": reverse("marketing_leads:orders:order_detail", args=[order.pk]),
    })
