from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from apps.catalogs.pricing_extras.models.pricing_extra_profile import PricingExtraProfile
from apps.finances.commissions.models.commission_profile import CommissionProfile

CoreUser = get_user_model()


class CommissionSplitService:
    @staticmethod
    def _compute_part(base_amount: Decimal, mode: str, value: Decimal, quantity: int = 1) -> Decimal:
        if not value or value <= 0:
            return Decimal("0.00")
        if mode == "percentage":
            return (base_amount * value / Decimal("100")).quantize(Decimal("0.01"))
        return (Decimal(str(value)) * Decimal(max(1, int(quantity or 1)))).quantize(Decimal("0.01"))

    @staticmethod
    def _resolve_eligible_referrer(order, owner):
        """5-Way Win-Win Rule: return referred_by user ONLY for eligible cross-shop online orders
        within the capped referral window (default 365 days). Never triggers for same-shop orders."""
        buyer = getattr(order, "user", None)
        if not buyer:
            return None
        # Skip walk-in offline POS orders if marked explicitly
        pay_mode = (getattr(order, "payment_method", "") or "").strip().lower()
        if pay_mode in {"pos", "pos_cash", "walkin_cash"}:
            return None

        ref_user = getattr(buyer, "referred_by", None)
        if not ref_user:
            mp = getattr(buyer, "member_profile", None)
            if mp:
                ref_user = getattr(mp, "referred_by", None)
        if not ref_user:
            return None
        # Cross-shop only (no self-referral, no duplicate bonus on Seller A's own shop)
        if ref_user.id == buyer.id or (owner and ref_user.id == owner.id):
            return None

        window_days = int(getattr(settings, "BROVEX_REFERRAL_WINDOW_DAYS", 365))
        joined = getattr(buyer, "date_joined", None)
        if window_days > 0 and joined:
            if timezone.now() > joined + timedelta(days=window_days):
                return None
        return ref_user

    @staticmethod
    @transaction.atomic
    def generate_splits_for_order(order):
        """
        Auto-split commissions for Superuser, Executive, Seller, and (5-Way Win-Win) Referrer.
        Cross-shop referral bonus is carved STRICTLY from Brovex's platform share (su_amt):
          - Seller B pays Rs 0 extra.
          - Seller B's assigned Executive keeps 100% of their share (zero double-payout).
          - Total platform fee (su_net + ref_amt) == original su_amt.
        """
        if CommissionProfile.objects.filter(order_id=order.order_number).exists():
            return list(CommissionProfile.objects.filter(order_id=order.order_number))

        superuser_user = CoreUser.objects.filter(is_superuser=True).order_by("id").first()
        ref_share_pct = Decimal(str(getattr(settings, "BROVEX_REFERRAL_SHARE_OF_PLATFORM_PCT", "20.00")))
        created_records = []

        for item in order.items.select_related("catalogue__owner").all():
            catalogue = item.catalogue
            if not catalogue:
                continue

            cfg = PricingExtraProfile.objects.filter(catalogue=catalogue).first()
            line_subtotal = Decimal(str(item.subtotal))
            qty = max(1, int(item.quantity or 1))
            owner = catalogue.owner or superuser_user

            su_mode = cfg.superuser_commission_mode if cfg else "percentage"
            su_val = Decimal(cfg.superuser_commission_value) if cfg else Decimal("5.00")
            ex_mode = cfg.executive_commission_mode if cfg else "percentage"
            ex_val = Decimal(cfg.executive_commission_value) if cfg else Decimal("0.00")
            se_mode = cfg.seller_commission_mode if cfg else "percentage"
            se_val = Decimal(cfg.seller_commission_value) if cfg else Decimal("0.00")

            # 1. Superuser / Platform Commission (minus optional capped cross-shop referrer share)
            su_amt = CommissionSplitService._compute_part(line_subtotal, su_mode, su_val, qty)
            ref_user = CommissionSplitService._resolve_eligible_referrer(order, owner)
            ref_amt = Decimal("0.00")
            if ref_user and su_amt > 0 and ref_share_pct > 0:
                capped_pct = min(Decimal("50.00"), ref_share_pct)
                ref_amt = (su_amt * capped_pct / Decimal("100")).quantize(Decimal("0.01"))
                if ref_amt > su_amt:
                    ref_amt = Decimal("0.00")
            su_net_amt = su_amt - ref_amt

            if su_net_amt > 0 and superuser_user:
                created_records.append(CommissionProfile.objects.create(
                    vendor=superuser_user,
                    order_ref=order,
                    order_id=order.order_number,
                    recipient_role="superuser",
                    total_amount=line_subtotal,
                    commission_percentage=su_val if su_mode == "percentage" else Decimal("0.00"),
                    commission_amount=su_net_amt,
                    payout_status="approved",
                ))

            # 1b. Cross-Shop Referral Bonus (Seller A, carved strictly from Brovex net fee)
            if ref_amt > 0 and ref_user:
                ref_effective_pct = (ref_amt * Decimal("100") / line_subtotal).quantize(Decimal("0.01")) if line_subtotal > 0 else Decimal("0.00")
                created_records.append(CommissionProfile.objects.create(
                    vendor=ref_user,
                    order_ref=order,
                    order_id=order.order_number,
                    recipient_role="referrer",
                    total_amount=line_subtotal,
                    commission_percentage=ref_effective_pct,
                    commission_amount=ref_amt,
                    payout_status="pending",
                ))

            # 2. Executive Commission (assigned_executive of Seller B / Merchant — zero double-payout)
            exec_amt = CommissionSplitService._compute_part(line_subtotal, ex_mode, ex_val, qty)
            exec_user = None
            if owner:
                sp = getattr(owner, "seller_profile", None)
                mp = getattr(owner, "merchants_profile", None) or getattr(owner, "merchant_profile", None)
                if sp and sp.assigned_executive:
                    exec_user = sp.assigned_executive.user
                elif mp and mp.assigned_executive:
                    exec_user = mp.assigned_executive.user
            if exec_amt > 0 and (exec_user or superuser_user):
                created_records.append(CommissionProfile.objects.create(
                    vendor=exec_user or superuser_user,
                    order_ref=order,
                    order_id=order.order_number,
                    recipient_role="executive",
                    total_amount=line_subtotal,
                    commission_percentage=ex_val if ex_mode == "percentage" else Decimal("0.00"),
                    commission_amount=exec_amt,
                    payout_status="pending",
                ))

            # 3. Seller / Owner Commission
            sel_amt = CommissionSplitService._compute_part(line_subtotal, se_mode, se_val, qty)
            if sel_amt > 0 and owner:
                created_records.append(CommissionProfile.objects.create(
                    vendor=owner,
                    order_ref=order,
                    order_id=order.order_number,
                    recipient_role="seller",
                    total_amount=line_subtotal,
                    commission_percentage=se_val if se_mode == "percentage" else Decimal("0.00"),
                    commission_amount=sel_amt,
                    payout_status="pending",
                ))

        return created_records
