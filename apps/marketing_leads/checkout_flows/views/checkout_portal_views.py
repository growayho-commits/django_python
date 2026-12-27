import json
import uuid

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.finances.payment_gateways.services.razorpay_service import RazorpayGatewayService
from apps.marketing_leads.carts.services.cart_service import CartCheckoutService
from apps.marketing_leads.checkout_flows.selectors.portal_selectors import CheckoutPortalSelector


@login_required
def checkout_portal_view(request):
    """Checkout page with address confirmation, payment method selection, and order placement."""
    summary = CartCheckoutService.build_cart_summary(request)
    if not summary["items"]:
        if request.method == "POST":
            messages.warning(request, "Your cart is empty. Add catalogues before checking out.")
            return redirect("catalogs:core_catalogs:catalogue_marketplace")
        _bank = _get_platform_bank()
        return render(request, "checkout_flows/checkout_portal.html", {
            "summary": summary,
            "addresses": locals().get("addresses", []),
            "default_address": locals().get("default_addr"),
            "razorpay_enabled": RazorpayGatewayService.is_configured(),
            "demo_payment_enabled": not RazorpayGatewayService.is_configured(),
            "platform_bank": _bank,
            "upi_deep_link": _build_upi_deep_link(_bank, 0),
            "cart_is_empty": True,
        })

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
        if payment_method not in ("razorpay", "bank_transfer", "upi_qr", "cod"):
            payment_method = "cod"
        payment_utr = (request.POST.get("payment_utr") or "").strip()[:120]
        payment_proof = request.FILES.get("payment_proof")

        if not shipping_address:
            messages.error(request, "Please enter a shipping address.")
        else:
            try:
                order = CartCheckoutService.place_order_from_cart(
                    request=request, shipping_address=shipping_address,
                    billing_address=billing_address, payment_method=payment_method,
                )
                try:
                    if payment_utr or payment_proof:
                        _uf = []
                        if payment_utr and hasattr(order, "payment_utr"):
                            order.payment_utr = payment_utr; _uf.append("payment_utr")
                        if payment_proof and hasattr(order, "payment_proof"):
                            order.payment_proof = payment_proof; _uf.append("payment_proof")
                        if _uf:
                            order.save(update_fields=_uf)
                except Exception:
                    pass
                messages.success(request, f"Order {order.order_number} placed successfully!")
                return redirect("marketing_leads:orders:order_detail", pk=order.pk)
            except ValueError as exc:
                messages.error(request, str(exc))

    return render(request, "checkout_flows/checkout_portal.html", {
        "summary": summary,
        "prefill_address": prefill_address,
        "razorpay_enabled": RazorpayGatewayService.is_configured(),
        "demo_payment_enabled": not RazorpayGatewayService.is_configured(),
        "platform_bank": _get_platform_bank(),
        "upi_deep_link": _build_upi_deep_link(_get_platform_bank(), summary.get("final_total", 0)),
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
    RazorpayGatewayService.attach_gateway_reference(order, body.get("razorpay_payment_id", ""))
    return JsonResponse({
        "status": "ok",
        "redirect_url": reverse("marketing_leads:orders:order_detail", args=[order.pk]),
    })


def _get_platform_bank():
    try:
        from apps.finances.bank_accounts.models.bank_account_profile import BankAccountProfile
        return BankAccountProfile.objects.filter(is_primary=True).first() or BankAccountProfile.objects.first()
    except Exception:
        return None


def _build_upi_deep_link(bank, amount):
    from urllib.parse import quote
    if not bank:
        return ""
    upi_id = (getattr(bank, "upi_id", "") or "").strip()
    if not upi_id:
        return ""
    payee = (getattr(bank, "account_holder_name", "") or "Brovex").strip()
    try:
        amt_str = f"{float(amount or 0):.2f}"
    except Exception:
        amt_str = "0.00"
    return f"upi://pay?pa={quote(upi_id)}&pn={quote(payee)}&am={amt_str}&cu=INR&tn=BROVEX"
