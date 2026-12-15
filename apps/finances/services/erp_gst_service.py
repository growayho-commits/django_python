from decimal import Decimal
from django.db.models import Sum
from apps.finances.taxes.models import (
    ERPBusinessProfile,
    ERPGSTRuleConfig,
    ERPPOSBill,
    ERPPurchaseExpenseBill,
)


def get_active_gst_rule():
    rule = ERPGSTRuleConfig.objects.filter(is_active=True).first()
    if rule:
        return rule
    return ERPGSTRuleConfig(
        rule_code="IN-GST-2026-DEFAULT",
        notification_no="Default Indian GST Rules",
        composition_rate=Decimal("1.00"),
        unregistered_threshold_goods=Decimal("4000000"),
        unregistered_threshold_services=Decimal("2000000"),
        eway_bill_threshold=Decimal("50000"),
        einvoice_turnover_threshold=Decimal("50000000"),
        free_erp_turnover_cap=Decimal("15000000"),
    )


def get_or_create_business_profile(user):
    sp = getattr(user, "seller_profile", None)
    mp = getattr(user, "merchant_profile", None)
    default_name = (
        (getattr(sp, "store_name", "") if sp else "")
        or (getattr(mp, "company_name", "") if mp else "")
        or getattr(user, "full_name", "")
        or getattr(user, "username", "")
        or getattr(user, "email", "")
        or "My Business"
    )[:160]
    default_gstin = (
        (getattr(sp, "gstin", "") if sp else "")
        or (getattr(mp, "gstin", "") if mp else "")
        or ""
    ).upper()[:20]
    default_phone = getattr(user, "phone", "") or ""
    profile, _ = ERPBusinessProfile.objects.get_or_create(
        owner=user,
        defaults={
            "business_name": default_name,
            "gstin": default_gstin,
            "phone": default_phone,
            "tax_regime": "REGULAR" if default_gstin else "NON_GST",
        },
    )
    return profile


def compute_gst_split(taxable, gst_rate, seller_state="33", buyer_state="33", tax_regime="REGULAR"):
    taxable = Decimal(str(taxable or 0))
    rate = Decimal(str(gst_rate or 0))
    regime = (tax_regime or "REGULAR").upper()
    if regime in ("NON_GST", "UNREGISTERED", "COMPOSITION") or rate <= 0:
        return {"cgst": Decimal("0.00"), "sgst": Decimal("0.00"), "igst": Decimal("0.00")}

    tax_amt = (taxable * rate / Decimal("100")).quantize(Decimal("0.01"))
    if (seller_state or "33").strip() == (buyer_state or "33").strip():
        half = (tax_amt / Decimal("2")).quantize(Decimal("0.01"))
        return {"cgst": half, "sgst": tax_amt - half, "igst": Decimal("0.00")}
    return {"cgst": Decimal("0.00"), "sgst": Decimal("0.00"), "igst": tax_amt}


def build_gst_returns_summary(user, year=None, month=None):
    profile = get_or_create_business_profile(user)
    rule = get_active_gst_rule()
    bills = ERPPOSBill.objects.filter(owner=user, status="POSTED")
    purchases = ERPPurchaseExpenseBill.objects.filter(owner=user)
    if year and month:
        bills = bills.filter(created_at__year=year, created_at__month=month)
        purchases = purchases.filter(bill_date__year=year, bill_date__month=month)

    out_agg = bills.aggregate(
        taxable=Sum("subtotal"),
        cgst=Sum("cgst_total"),
        sgst=Sum("sgst_total"),
        igst=Sum("igst_total"),
        total=Sum("grand_total"),
    )
    itc_agg = purchases.filter(itc_eligible=True).aggregate(
        taxable=Sum("taxable_amount"),
        cgst=Sum("cgst_amount"),
        sgst=Sum("sgst_amount"),
        igst=Sum("igst_amount"),
    )

    out_cgst = out_agg["cgst"] or Decimal("0.00")
    out_sgst = out_agg["sgst"] or Decimal("0.00")
    out_igst = out_agg["igst"] or Decimal("0.00")
    in_cgst = itc_agg["cgst"] or Decimal("0.00")
    in_sgst = itc_agg["sgst"] or Decimal("0.00")
    in_igst = itc_agg["igst"] or Decimal("0.00")

    b2b = []
    b2c_total = Decimal("0.00")
    for b in bills:
        if b.customer_gstin:
            b2b.append({
                "bill_number": b.bill_number,
                "ctin": b.customer_gstin,
                "val": float(b.grand_total),
                "txval": float(b.subtotal),
                "cgst": float(b.cgst_total),
                "sgst": float(b.sgst_total),
                "igst": float(b.igst_total),
            })
        else:
            b2c_total += b.grand_total

    return {
        "regime": profile.tax_regime,
        "gstin": profile.gstin,
        "exempt": profile.tax_regime == "NON_GST",
        "rule_code": rule.rule_code,
        "gstr1": {
            "b2b_count": len(b2b),
            "b2b": b2b,
            "b2c_total": float(b2c_total),
            "total_outward_taxable": float(out_agg["taxable"] or 0),
        },
        "gstr3b": {
            "output_tax": {"cgst": float(out_cgst), "sgst": float(out_sgst), "igst": float(out_igst)},
            "input_itc": {"cgst": float(in_cgst), "sgst": float(in_sgst), "igst": float(in_igst)},
            "net_payable": {
                "cgst": float(max(Decimal("0.00"), out_cgst - in_cgst)),
                "sgst": float(max(Decimal("0.00"), out_sgst - in_sgst)),
                "igst": float(max(Decimal("0.00"), out_igst - in_igst)),
            },
        },
    }
