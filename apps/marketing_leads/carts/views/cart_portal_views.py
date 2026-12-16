from decimal import Decimal
from django.apps import apps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.marketing_leads.carts.selectors.portal_selectors import CartPortalSelector
from apps.marketing_leads.carts.services.cart_service import CartCheckoutService


@login_required
def my_cart_view(request):
    """Unified Cart & ERP Quotes page: Marketplace cart items + ERP Quotes/Estimates."""
    SalesDoc = apps.get_model("taxes", "ERPSalesDocument")

    if request.method == "POST":
        action = request.POST.get("action")
        cart = request.session.get("hm_cart", {})

        if action == "update_qty":
            cart_key = request.POST.get("cart_key", "")
            if cart_key in cart:
                try:
                    new_qty = max(1, int(request.POST.get("quantity") or 1))
                except ValueError:
                    new_qty = 1
                cart[cart_key]["quantity"] = new_qty
                request.session["hm_cart"] = cart
                request.session.modified = True
                messages.success(request, "Cart quantity updated.")

        elif action == "remove_item":
            cart_key = request.POST.get("cart_key", "")
            if cart_key in cart:
                del cart[cart_key]
                request.session["hm_cart"] = cart
                request.session.modified = True
                messages.info(request, "Item removed from cart.")

        elif action == "apply_coupon":
            code = request.POST.get("coupon_code", "").strip()
            coupon = CartPortalSelector.find_active_coupon(code)
            if not coupon:
                messages.error(request, "Invalid or expired coupon code.")
            else:
                request.session["hm_coupon"] = coupon.code
                request.session.modified = True
                messages.success(request, f"Coupon '{coupon.code}' applied.")

        elif action == "remove_coupon":
            request.session.pop("hm_coupon", None)
            request.session.modified = True
            messages.info(request, "Coupon removed.")

        elif action == "convert_quote_to_order":
            quote_id = request.POST.get("quote_id")
            qdoc = get_object_or_404(
                SalesDoc,
                Q(owner=request.user) | Q(party_email=request.user.email),
                pk=quote_id,
                doc_type="QUOTE",
            )
            so = SalesDoc.objects.create(
                owner=qdoc.owner,
                doc_type="SALES_ORDER",
                doc_number=f"SO-{timezone.now().strftime('%y%m%d%H%M%S')}",
                party=qdoc.party,
                party_name=qdoc.party_name,
                party_gstin=qdoc.party_gstin,
                party_email=qdoc.party_email,
                doc_date=timezone.localdate(),
                items_json=qdoc.items_json,
                subtotal=qdoc.subtotal,
                tax_amount=qdoc.tax_amount,
                grand_total=qdoc.grand_total,
                amount_paid=Decimal("0"),
                status="CONFIRMED",
                notes=f"Converted from Quote {qdoc.doc_number}",
            )
            qdoc.status = "CONVERTED"
            qdoc.save(update_fields=["status"])
            messages.success(request, f"Quote {qdoc.doc_number} converted to Sales Order {so.doc_number}.")
            return redirect("marketing_leads:orders:my_orders")

        return redirect("marketing_leads:carts:my_cart")

    summary = CartCheckoutService.build_cart_summary(request)
    erp_quotes = list(
        SalesDoc.objects.filter(doc_type="QUOTE")
        .filter(Q(owner=request.user) | Q(party_email=request.user.email))
        .order_by("-doc_date", "-id")[:25]
    )
    return render(request, "carts/my_cart.html", {
        "summary": summary,
        "erp_quotes": erp_quotes,
    })
