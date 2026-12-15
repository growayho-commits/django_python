import re
from datetime import timedelta
from decimal import Decimal
from urllib.parse import quote
from django.utils import timezone

from apps.finances.taxes.models.erp_models import (
    ERPKhataEntry,
    ERPParty,
    ERPPurchaseDocument,
    ERPSalesDocument,
)


def parse_tamil_tanglish_bookkeeping(text: str):
    raw = (text or "").strip()
    low = raw.lower()
    amt_match = re.search(r"(?:rs\.?|₹|inr)?\s*(\d+(?:\.\d{1,2})?)", low)
    amount = Decimal(amt_match.group(1)) if amt_match else Decimal("0")

    gst_match = re.search(r"(\d{1,2})\s*%\s*gst", low)
    gst_rate = Decimal(gst_match.group(1)) if gst_match else Decimal("0")

    # Detect direction: paid/kuduthen/expense vs received/vanthuchu/sale
    if any(k in low for k in ["kuduthen", "paid", "bought", "purchase", "expense", "செலவு", "கொடுத்தேன்", "வாங்கினேன்"]):
        entry_kind = "EXPENSE_OR_PAID"
    elif any(k in low for k in ["vanthuchu", "received", "sold", "sale", "வந்தது", "விற்றேன்"]):
        entry_kind = "RECEIPT_OR_SALE"
    else:
        entry_kind = "KHATA_NOTE"

    mode = "UPI" if "upi" in low or "gpay" in low or "phonepe" in low else ("BANK" if "bank" in low or "neft" in low else "CASH")
    words = [w for w in re.split(r"\s+", raw) if w and not re.match(r"^(rs\.?|₹|\d+|kuduthen|paid|vanthuchu|received|cash|upi|gst|%)$", w, re.I)]
    party_guess = re.sub(r"[-']?(kku|ku|kitta|odaiya)$", "", words[0], flags=re.I) if words else "Walk-in / General"

    return {
        "raw_text": raw,
        "entry_kind": entry_kind,
        "party_guess": party_guess[:120],
        "amount": str(amount),
        "gst_rate": str(gst_rate),
        "payment_mode": mode,
    }


def compute_itc_risk_radar(user):
    today = timezone.localdate()
    cutoff_45 = today - timedelta(days=45)
    bills = ERPPurchaseDocument.objects.filter(owner=user, doc_type__in=["BILL", "EXPENSE"])
    missing_2b = []
    msme_43bh_risk = []
    for b in bills:
        if getattr(b, "gstr2b_status", "") in ("MISSING", "MISMATCH", ""):
            missing_2b.append({
                "id": b.id,
                "doc_number": b.doc_number,
                "party_name": b.party_name,
                "total": str(b.grand_total),
                "status": b.gstr2b_status or "UNMATCHED",
            })
        if (b.grand_total - b.amount_paid) > 0 and b.doc_date and b.doc_date <= cutoff_45:
            msme_43bh_risk.append({
                "id": b.id,
                "doc_number": b.doc_number,
                "party_name": b.party_name,
                "days_overdue": (today - b.doc_date).days,
                "balance_due": str(b.grand_total - b.amount_paid),
            })
    return {
        "gstr2b_risk_count": len(missing_2b),
        "gstr2b_risks": missing_2b[:25],
        "msme_43bh_count": len(msme_43bh_risk),
        "msme_43bh_risks": msme_43bh_risk[:25],
    }


def compute_party_trust_and_upi(user, upi_vpa="brovex@upi"):
    parties = ERPParty.objects.filter(owner=user).order_by("name")[:100]
    rows = []
    for p in parties:
        inv_cnt = ERPSalesDocument.objects.filter(owner=user, party=p).count()
        overdue_cnt = ERPSalesDocument.objects.filter(owner=user, party=p, grand_total__gt=0, due_date__lt=timezone.localdate()).count()
        score = max(35, min(100, 85 + (inv_cnt * 2) - (overdue_cnt * 12) + (5 if p.gstin else 0)))
        net_bal = (p.receivable_balance or Decimal("0")) - (p.payable_balance or Decimal("0"))
        upi_link = ""
        if net_bal > 0:
            upi_link = f"upi://pay?pa={quote(upi_vpa)}&pn={quote(p.name)}&am={net_bal:.2f}&cu=INR&tn={quote('Brovex Net Settlement')}"
        rows.append({
            "id": p.id,
            "name": p.name,
            "gstin": p.gstin,
            "trust_score": score,
            "net_balance": str(net_bal),
            "upi_link": upi_link,
        })
    return rows
