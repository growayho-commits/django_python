from decimal import Decimal
from django.conf import settings
from django.db import models
from django.utils import timezone


class ExecutiveIncentiveRule(models.Model):
    rule_code = models.CharField(max_length=40, unique=True, default="DEFAULT_PHASE_1")
    max_sellers_per_executive = models.PositiveIntegerField(default=40)
    ideal_sellers_per_executive = models.PositiveIntegerField(default=25)
    gate1_onboarding_bonus = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("200.00"))
    gate2_first_order_bonus = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("300.00"))
    gate3_revenue_pct = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("1.00"))
    cooling_window_days = models.PositiveIntegerField(default=7)
    merchant_ops_enabled = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.rule_code} (Cap: {self.max_sellers_per_executive} Sellers)"


class ExecutiveIncentiveLedger(models.Model):
    GATE_TYPES = [
        ("GATE_1_ONBOARDING", "Gate 1: Seller Verified + 10 SKUs"),
        ("GATE_2_FIRST_ORDER", "Gate 2: First Delivered Order"),
        ("GATE_3_REVENUE_SHARE", "Gate 3: 90-Day Revenue Share"),
    ]
    STATUS_CHOICES = [
        ("PENDING_WINDOW", "Pending Cooling Window"),
        ("ELIGIBLE", "Eligible for Payout"),
        ("FROZEN", "Frozen / Under Review"),
        ("PAID", "Paid & Settled"),
        ("CLAWED_BACK", "Clawed Back (RTO / Return)"),
    ]

    executive = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="executive_incentives"
    )
    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="executive_sourced_incentives"
    )
    gate_type = models.CharField(max_length=32, choices=GATE_TYPES)
    source_ref = models.CharField(max_length=100, db_index=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="PENDING_WINDOW")
    eligible_after = models.DateField(default=timezone.localdate)
    journal_entry_id = models.CharField(max_length=64, blank=True, default="")
    notes = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["executive", "gate_type", "source_ref"],
                name="uniq_incentive_gate_source",
            )
        ]

    def __str__(self):
        return f"{self.executive_id} | {self.gate_type} | {self.source_ref} | {self.amount} ({self.status})"
