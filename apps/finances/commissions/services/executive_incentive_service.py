from datetime import timedelta
from decimal import Decimal
from django.apps import apps
from django.db.models import Sum
from django.utils import timezone

from apps.finances.commissions.models.executive_incentive import (
    ExecutiveIncentiveLedger,
    ExecutiveIncentiveRule,
)


class ExecutiveIncentiveService:
    @staticmethod
    def get_active_rule() -> ExecutiveIncentiveRule:
        rule = ExecutiveIncentiveRule.objects.filter(is_active=True).order_by("-id").first()
        if not rule:
            rule, _ = ExecutiveIncentiveRule.objects.get_or_create(rule_code="DEFAULT_PHASE_1")
        return rule

    @classmethod
    def check_executive_seller_capacity(cls, executive_user) -> dict:
        rule = cls.get_active_rule()
        from django.contrib.auth import get_user_model
        CoreUser = get_user_model()
        current = 0
        if hasattr(CoreUser, "referred_by"):
            current = CoreUser.objects.filter(referred_by=executive_user).count()
        else:
            current = (
                ExecutiveIncentiveLedger.objects.filter(executive=executive_user, seller__isnull=False)
                .values("seller_id")
                .distinct()
                .count()
            )
        return {
            "can_assign": current < rule.max_sellers_per_executive,
            "current_sellers": current,
            "ideal_cap": rule.ideal_sellers_per_executive,
            "max_cap": rule.max_sellers_per_executive,
            "merchant_ops_enabled": rule.merchant_ops_enabled,
        }

    @classmethod
    def record_gate_incentive(cls, executive, seller, gate_type: str, source_ref: str, amount=None, notes: str = ""):
        rule = cls.get_active_rule()
        if amount is None:
            if gate_type == "GATE_1_ONBOARDING":
                amount = rule.gate1_onboarding_bonus
            elif gate_type == "GATE_2_FIRST_ORDER":
                amount = rule.gate2_first_order_bonus
            else:
                amount = Decimal("0.00")
        else:
            amount = Decimal(str(amount))
        eligible_after = timezone.localdate() + timedelta(days=rule.cooling_window_days)
        obj, created = ExecutiveIncentiveLedger.objects.get_or_create(
            executive=executive,
            gate_type=gate_type,
            source_ref=source_ref[:100],
            defaults={
                "seller": seller,
                "amount": amount,
                "status": "PENDING_WINDOW",
                "eligible_after": eligible_after,
                "notes": notes[:255],
            },
        )
        return obj, created

    @staticmethod
    def unlock_eligible_incentives() -> int:
        today = timezone.localdate()
        return ExecutiveIncentiveLedger.objects.filter(
            status="PENDING_WINDOW", eligible_after__lte=today
        ).update(status="ELIGIBLE")

    @staticmethod
    def clawback_by_source(source_ref: str, reason: str = "RTO / Return") -> int:
        return ExecutiveIncentiveLedger.objects.filter(
            source_ref=source_ref, status__in=["PENDING_WINDOW", "ELIGIBLE"]
        ).update(status="CLAWED_BACK", notes=reason[:255])

    @classmethod
    def get_wallet_summary(cls, executive_user) -> dict:
        cls.unlock_eligible_incentives()
        qs = ExecutiveIncentiveLedger.objects.filter(executive=executive_user)
        def _sum(st):
            return float(qs.filter(status=st).aggregate(t=Sum("amount"))["t"] or 0)
        return {
            "capacity": cls.check_executive_seller_capacity(executive_user),
            "pending_window": _sum("PENDING_WINDOW"),
            "eligible": _sum("ELIGIBLE"),
            "paid": _sum("PAID"),
            "clawed_back": _sum("CLAWED_BACK"),
            "entries": [
                {
                    "id": e.id,
                    "gate_type": e.gate_type,
                    "source_ref": e.source_ref,
                    "amount": float(e.amount),
                    "status": e.status,
                    "eligible_after": e.eligible_after.isoformat(),
                    "notes": e.notes,
                }
                for e in qs[:50]
            ],
        }


    @classmethod
    def settle_eligible_incentives(cls, executive_user, settlement_ref: str = "") -> dict:
        cls.unlock_eligible_incentives()
        qs = ExecutiveIncentiveLedger.objects.filter(executive=executive_user, status="ELIGIBLE")
        total = qs.aggregate(t=Sum("amount"))["t"] or Decimal("0.00")
        count = qs.count()
        if count:
            note_suffix = f" | Settled {settlement_ref}" if settlement_ref else " | Settled"
            for item in qs:
                item.status = "PAID"
                item.notes = (item.notes + note_suffix)[:255]
                item.save(update_fields=["status", "notes", "updated_at"])
        return {"settled_count": count, "settled_amount": float(total)}


    @classmethod
    def process_order_delivered(cls, order) -> int:
        ExecutiveProfile = apps.get_model("executives", "ExecutiveProfile")
        created_count = 0
        seen_sellers = set()
        for item in order.items.select_related("catalogue__owner").all():
            seller = getattr(getattr(item, "catalogue", None), "owner", None)
            if not seller or seller.id in seen_sellers:
                continue
            seen_sellers.add(seller.id)
            referrer = getattr(seller, "referred_by", None)
            if referrer and ExecutiveProfile.objects.filter(user=referrer, is_active_agent=True).exists():
                _, created = cls.record_gate_incentive(
                    executive=referrer,
                    seller=seller,
                    gate_type="GATE_2_FIRST_ORDER",
                    source_ref=f"SELLER_FIRST_ORDER_{seller.id}",
                    notes=f"First delivered order {order.order_number}",
                )
                if created:
                    created_count += 1
        return created_count

    @classmethod
    def clawback_order_incentives(cls, order, reason: str = "Order Cancelled / RTO") -> int:
        total = cls.clawback_by_source(f"ORDER_{order.order_number}", reason=reason)
        for item in order.items.select_related("catalogue__owner").all():
            seller = getattr(getattr(item, "catalogue", None), "owner", None)
            if seller:
                total += ExecutiveIncentiveLedger.objects.filter(
                    seller=seller,
                    gate_type="GATE_2_FIRST_ORDER",
                    notes__icontains=str(order.order_number),
                    status__in=["PENDING_WINDOW", "ELIGIBLE"],
                ).update(status="CLAWED_BACK", notes=reason[:255])
        return total
