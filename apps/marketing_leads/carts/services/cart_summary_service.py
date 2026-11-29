from decimal import Decimal

from django.utils import timezone

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.services.pricing_calculator_service import CataloguePricingCalculatorService
from apps.marketing_leads.carts.models.cart_profile import CartItem, CartProfile
from apps.marketing_leads.coupons_discounts.models.coupon_profile import CouponDiscountProfile


class CartSummaryService:
    @staticmethod
    def build_cart_summary(request):
        """Build live cart items, subtotal, coupon discount, and final total from session cart."""
        session_cart = request.session.get("hm_cart", {})
        items = []
        subtotal = Decimal("0.00")

        for cart_key, entry in session_cart.items():
            cat_id = entry.get("catalogue_id")
            catalogue = CoreCatalogProfile.objects.filter(pk=cat_id, approval_status="approved").first()
            if not catalogue:
                continue

            min_qty = catalogue.min_order_quantity or 1
            qty = max(min_qty, int(entry.get("quantity") or min_qty))
            pricing = CataloguePricingCalculatorService.calculate_price_breakdown(catalogue, quantity=qty)
            line_total = Decimal(str(pricing.get("final_total") or (catalogue.base_price * qty)))
            raw_unit = (
                pricing.get("unit_price")
                or pricing.get("effective_unit_price")
                or pricing.get("adjusted_unit_price")
                or (line_total / max(1, qty))
            )
            items.append({
                "cart_key": cart_key,
                "catalogue": catalogue,
                "variant_label": entry.get("variant_label", ""),
                "quantity": qty,
                "unit_price": Decimal(str(raw_unit)),
                "gst_amount": Decimal(str(pricing.get("gst_amount") or 0)),
                "line_total": line_total,
            })
            subtotal += line_total

        coupon_code = (request.session.get("hm_coupon") or "").strip()
        discount_amount = Decimal("0.00")
        applied_coupon = None

        if coupon_code and subtotal > 0:
            now = timezone.now()
            coupon = CouponDiscountProfile.objects.filter(
                code__iexact=coupon_code, is_active=True, valid_from__lte=now, valid_until__gte=now,
            ).first()
            if coupon and subtotal >= coupon.min_purchase_amount:
                applied_coupon = coupon
                if coupon.discount_type == "percentage":
                    discount_amount = (subtotal * coupon.discount_value / Decimal("100")).quantize(Decimal("0.01"))
                else:
                    discount_amount = min(subtotal, coupon.discount_value)
            else:
                request.session.pop("hm_coupon", None)

        final_total = max(Decimal("0.00"), subtotal - discount_amount)
        return {
            "items": items,
            "subtotal": subtotal.quantize(Decimal("0.01")),
            "applied_coupon": applied_coupon,
            "discount_amount": discount_amount.quantize(Decimal("0.01")),
            "final_total": final_total.quantize(Decimal("0.01")),
        }

    @staticmethod
    def sync_db_cart(user, summary):
        """Sync session cart items to CartProfile & CartItem in DB."""
        cart, _ = CartProfile.objects.get_or_create(user=user)
        cart.items.all().delete()
        for item in summary["items"]:
            CartItem.objects.create(
                cart=cart,
                product_id=item["catalogue"].sku,
                quantity=item["quantity"],
                unit_price=item["unit_price"],
            )
        return cart
