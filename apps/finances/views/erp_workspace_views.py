from apps.finances.services.business_health_service import build_business_health_cards
import csv
import io
import json
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q, Sum
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.finances.services.erp_gst_service import (
    build_gst_returns_summary,
    compute_gst_split,
    get_active_gst_rule,
    get_or_create_business_profile,
)
from apps.finances.taxes.models import (
    ERPBankStatementLine,
    ERPBOMItem,
    ERPBusinessProfile,
    ERPItem,
    ERPKhataEntry,
    ERPPOSBill,
    ERPPurchaseExpenseBill,
    ERPRecurringInvoiceRule,
)


def _json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return {}


@login_required
def erp_workspace_view(request):
    profile = get_or_create_business_profile(request.user)
    rule = get_active_gst_rule()
    gst_summary = build_gst_returns_summary(request.user)
    online_purchase_orders = []
    try:
        from django.apps import apps as django_apps
        OrderProfile = django_apps.get_model("orders", "OrderProfile")
        for o in OrderProfile.objects.filter(user=request.user).order_by("-created_at")[:50]:
            online_purchase_orders.append({
                "id": o.id,
                "number": getattr(o, "order_number", None) or f"ORD-{o.id}",
                "status": str(getattr(o, "status", "PENDING")).upper(),
                "total": getattr(o, "total_amount", 0) or 0,
                "date": o.created_at.strftime("%Y-%m-%d") if getattr(o, "created_at", None) else "",
            })
    except Exception:
        online_purchase_orders = []
    return render(request, "finances/erp_workspace.html", {
        "online_purchase_orders": online_purchase_orders,
        "profile": profile,
        "gst_rule": rule,
        "gst_summary": gst_summary,
        "health": build_business_health_cards(request.user),
    })


@login_required
@require_http_methods(["GET", "POST"])
def erp_profile_api(request):
    profile = get_or_create_business_profile(request.user)
    if request.method == "GET":
        rule = get_active_gst_rule()
        return JsonResponse({
            "business_name": profile.business_name,
            "gstin": profile.gstin,
            "state_code": profile.state_code,
            "tax_regime": profile.tax_regime,
            "composition_rate": float(profile.composition_rate),
            "annual_turnover_inr": float(profile.annual_turnover_inr),
            "is_free_tier": profile.is_free_tier,
            "free_cap_inr": float(rule.free_erp_turnover_cap),
            "upi_id": profile.upi_id,
            "phone": profile.phone,
            "address": profile.address,
            "rule_code": rule.rule_code,
            "notification_no": rule.notification_no,
        })

    data = _json_body(request)
    profile.business_name = (data.get("business_name") or profile.business_name).strip()[:160]
    profile.gstin = (data.get("gstin") or "").strip().upper()[:20]
    profile.state_code = (data.get("state_code") or profile.state_code or "33").strip()[:4]
    regime = (data.get("tax_regime") or profile.tax_regime).strip().upper()
    if regime in ("REGULAR", "COMPOSITION", "NON_GST"):
        profile.tax_regime = regime
    if data.get("annual_turnover_inr") is not None:
        profile.annual_turnover_inr = Decimal(str(data.get("annual_turnover_inr") or 0))
    if data.get("composition_rate") is not None:
        profile.composition_rate = Decimal(str(data.get("composition_rate") or 1))
    profile.upi_id = (data.get("upi_id") or "").strip()[:120]
    profile.phone = (data.get("phone") or "").strip()[:30]
    profile.address = (data.get("address") or "").strip()
    profile.save()
    return JsonResponse({"ok": True, "is_free_tier": profile.is_free_tier, "tax_regime": profile.tax_regime})


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_items_api(request):
    if request.method == "GET":
        q = (request.GET.get("q") or "").strip()
        qs = ERPItem.objects.filter(owner=request.user)
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(sku__icontains=q) | Q(hsn_sac__icontains=q))
        items = [
            {
                "id": it.id,
                "sku": it.sku,
                "name": it.name,
                "hsn_sac": it.hsn_sac,
                "unit": it.unit,
                "mrp": float(it.mrp),
                "sale_price": float(it.sale_price),
                "purchase_price": float(it.purchase_price),
                "gst_rate": float(it.gst_rate),
                "stock_qty": float(it.stock_qty),
                "is_service": it.is_service,
            }
            for it in qs[:100]
        ]
        return JsonResponse({"items": items})

    if request.method == "DELETE":
        pk = request.GET.get("id")
        ERPItem.objects.filter(owner=request.user, pk=pk).delete()
        return JsonResponse({"ok": True})

    data = _json_body(request)
    name = (data.get("name") or "").strip()
    if not name:
        return JsonResponse({"error": "Item name is required"}, status=400)
    it = ERPItem.objects.create(
        owner=request.user,
        sku=(data.get("sku") or "").strip()[:64],
        name=name[:200],
        hsn_sac=(data.get("hsn_sac") or "").strip()[:20],
        unit=(data.get("unit") or "pcs").strip()[:20],
        mrp=Decimal(str(data.get("mrp") or data.get("sale_price") or 0)),
        sale_price=Decimal(str(data.get("sale_price") or 0)),
        purchase_price=Decimal(str(data.get("purchase_price") or 0)),
        gst_rate=Decimal(str(data.get("gst_rate") if data.get("gst_rate") is not None else 5)),
        stock_qty=Decimal(str(data.get("stock_qty") or 0)),
        is_service=bool(data.get("is_service", False)),
    )
    return JsonResponse({"ok": True, "id": it.id, "name": it.name})


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_bom_api(request):
    if request.method == "GET":
        boms = ERPBOMItem.objects.filter(owner=request.user).select_related("finished_item", "raw_item")
        rows = []
        for b in boms:
            eff_qty = b.qty_required * (Decimal("1") + b.wastage_pct / Decimal("100"))
            est_cost = (eff_qty * b.raw_item.purchase_price).quantize(Decimal("0.01"))
            rows.append({
                "id": b.id,
                "finished_item_id": b.finished_item_id,
                "finished_name": b.finished_item.name,
                "raw_item_id": b.raw_item_id,
                "raw_name": b.raw_item.name,
                "qty_required": float(b.qty_required),
                "wastage_pct": float(b.wastage_pct),
                "raw_stock": float(b.raw_item.stock_qty),
                "est_cost": float(est_cost),
            })
        return JsonResponse({"boms": rows})

    if request.method == "DELETE":
        ERPBOMItem.objects.filter(owner=request.user, pk=request.GET.get("id")).delete()
        return JsonResponse({"ok": True})

    data = _json_body(request)
    if data.get("action") == "produce":
        fin_id = data.get("finished_item_id")
        qty_to_make = Decimal(str(data.get("qty") or 1))
        if qty_to_make <= 0:
            return JsonResponse({"error": "Quantity must be positive"}, status=400)
        with transaction.atomic():
            fin = get_object_or_404(ERPItem, owner=request.user, pk=fin_id)
            comps = ERPBOMItem.objects.filter(owner=request.user, finished_item=fin).select_related("raw_item")
            if not comps.exists():
                return JsonResponse({"error": "No BOM defined for this item"}, status=400)
            for c in comps:
                consume = c.qty_required * (Decimal("1") + c.wastage_pct / Decimal("100")) * qty_to_make
                c.raw_item.stock_qty = max(Decimal("0"), c.raw_item.stock_qty - consume)
                c.raw_item.save(update_fields=["stock_qty"])
            fin.stock_qty += qty_to_make
            fin.save(update_fields=["stock_qty"])
        return JsonResponse({"ok": True, "new_stock": float(fin.stock_qty)})

    fin = get_object_or_404(ERPItem, owner=request.user, pk=data.get("finished_item_id"))
    raw = get_object_or_404(ERPItem, owner=request.user, pk=data.get("raw_item_id"))
    if fin.id == raw.id:
        return JsonResponse({"error": "Finished and raw item cannot be the same"}, status=400)
    bom, _ = ERPBOMItem.objects.update_or_create(
        owner=request.user,
        finished_item=fin,
        raw_item=raw,
        defaults={
            "qty_required": Decimal(str(data.get("qty_required") or 1)),
            "wastage_pct": Decimal(str(data.get("wastage_pct") or 0)),
            "notes": (data.get("notes") or "")[:200],
        },
    )
    return JsonResponse({"ok": True, "id": bom.id})


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_pos_bills_api(request):
    if request.method == "GET":
        bills = ERPPOSBill.objects.filter(owner=request.user)[:50]
        return JsonResponse({
            "bills": [
                {
                    "id": b.id,
                    "bill_number": b.bill_number,
                    "bill_title": b.bill_title,
                    "customer_name": b.customer_name,
                    "customer_phone": b.customer_phone,
                    "payment_mode": b.payment_mode,
                    "subtotal": float(b.subtotal),
                    "cgst_total": float(b.cgst_total),
                    "sgst_total": float(b.sgst_total),
                    "igst_total": float(b.igst_total),
                    "discount_total": float(b.discount_total),
                    "grand_total": float(b.grand_total),
                    "status": b.status,
                    "created_at": b.created_at.strftime("%Y-%m-%d %H:%M"),
                }
                for b in bills
            ]
        })

    if request.method == "DELETE":
        ERPPOSBill.objects.filter(owner=request.user, pk=request.GET.get("id"), status="DRAFT").delete()
        return JsonResponse({"ok": True})

    data = _json_body(request)
    profile = get_or_create_business_profile(request.user)
    raw_items = data.get("items") or []
    if not raw_items:
        return JsonResponse({"error": "Add at least one item"}, status=400)

    status = (data.get("status") or "POSTED").upper()
    if status not in ("DRAFT", "POSTED"):
        status = "POSTED"
    payment_mode = (data.get("payment_mode") or "CASH").upper()
    buyer_state = (data.get("customer_state_code") or profile.state_code or "33").strip()[:4]
    upi_disc_pct = Decimal(str(data.get("upi_discount_pct") or (1 if payment_mode == "UPI" and data.get("apply_upi_discount") else 0)))

    computed_lines = []
    subtotal = Decimal("0.00")
    cgst_sum = Decimal("0.00")
    sgst_sum = Decimal("0.00")
    igst_sum = Decimal("0.00")

    with transaction.atomic():
        for row in raw_items:
            qty = Decimal(str(row.get("qty") or 1))
            price = Decimal(str(row.get("price") or 0))
            rate = Decimal(str(row.get("gst_rate") or 0))
            line_taxable = (qty * price).quantize(Decimal("0.01"))
            split = compute_gst_split(
                line_taxable, rate, profile.state_code, buyer_state, profile.tax_regime
            )
            subtotal += line_taxable
            cgst_sum += split["cgst"]
            sgst_sum += split["sgst"]
            igst_sum += split["igst"]

            item_id = row.get("item_id")
            if status == "POSTED" and item_id:
                it = ERPItem.objects.filter(owner=request.user, pk=item_id, is_service=False).first()
                if it:
                    it.stock_qty = max(Decimal("0"), it.stock_qty - qty)
                    it.save(update_fields=["stock_qty"])

            computed_lines.append({
                "item_id": item_id,
                "name": (row.get("name") or "Item")[:160],
                "qty": float(qty),
                "price": float(price),
                "gst_rate": 0.0 if profile.tax_regime in ("NON_GST", "COMPOSITION") else float(rate),
                "taxable": float(line_taxable),
                "cgst": float(split["cgst"]),
                "sgst": float(split["sgst"]),
                "igst": float(split["igst"]),
                "line_total": float(line_taxable + split["cgst"] + split["sgst"] + split["igst"]),
            })

        gross = subtotal + cgst_sum + sgst_sum + igst_sum
        discount_total = (gross * upi_disc_pct / Decimal("100")).quantize(Decimal("0.01")) if upi_disc_pct > 0 else Decimal("0.00")
        grand_total = max(Decimal("0.00"), gross - discount_total)
        bill_title = "BILL OF SUPPLY / RETAIL BILL" if profile.tax_regime in ("NON_GST", "COMPOSITION") else "TAX INVOICE"

        next_seq = ERPPOSBill.objects.filter(owner=request.user).count() + 1
        bill_number = f"POS-U{request.user.id}-{next_seq:04d}"

        bill = ERPPOSBill.objects.create(
            owner=request.user,
            bill_number=bill_number,
            bill_title=bill_title,
            customer_user_id=data.get("customer_user_id") or None,
            customer_name=(data.get("customer_name") or "Walk-in Customer").strip()[:160],
            customer_phone=(data.get("customer_phone") or "").strip()[:30],
            customer_gstin=(data.get("customer_gstin") or "").strip().upper()[:20],
            customer_state_code=buyer_state,
            payment_mode=payment_mode,
            upi_discount_pct=upi_disc_pct,
            items_json=computed_lines,
            subtotal=subtotal,
            cgst_total=cgst_sum,
            sgst_total=sgst_sum,
            igst_total=igst_sum,
            discount_total=discount_total,
            grand_total=grand_total,
            status=status,
            posted_at=timezone.now() if status == "POSTED" else None,
        )

        if status == "POSTED" and payment_mode == "CREDIT":
            ERPKhataEntry.objects.create(
                owner=request.user,
                party_name=bill.customer_name,
                party_phone=bill.customer_phone,
                party_type="CUSTOMER",
                entry_type="CREDIT_GIVEN",
                amount=grand_total,
                reference_no=bill.bill_number,
                notes="POS Credit Bill",
            )

    return JsonResponse({
        "ok": True,
        "id": bill.id,
        "bill_number": bill.bill_number,
        "bill_title": bill.bill_title,
        "grand_total": float(bill.grand_total),
        "print_url": f"/api/v1/finances/erp/pos/{bill.id}/print/",
    })


@login_required
def erp_pos_receipt_print_view(request, pk):
    bill = get_object_or_404(ERPPOSBill, owner=request.user, pk=pk)
    profile = get_or_create_business_profile(request.user)
    return render(request, "finances/erp_pos_receipt.html", {"bill": bill, "profile": profile})


@login_required
@require_http_methods(["GET", "POST"])
def erp_members_api(request):
    U = get_user_model()
    if request.method == "GET":
        q = (request.GET.get("q") or "").strip()
        qs = U.objects.filter(Q(referred_by=request.user)).distinct()
        if q:
            qs = qs.filter(Q(full_name__icontains=q) | Q(phone__icontains=q) | Q(email__icontains=q) | Q(username__icontains=q))
        return JsonResponse({
            "members": [
                {
                    "id": u.id,
                    "name": getattr(u, "full_name", "") or getattr(u, "username", "") or getattr(u, "email", ""),
                    "phone": getattr(u, "phone", "") or "",
                    "email": getattr(u, "email", "") or "",
                }
                for u in qs[:30]
            ]
        })

    data = _json_body(request)
    name = (data.get("name") or "").strip()
    phone = "".join(ch for ch in (data.get("phone") or "") if ch.isdigit())[-10:]
    if not (name and len(phone) == 10):
        return JsonResponse({"error": "Enter name and 10-digit mobile"}, status=400)
    u = U.objects.filter(phone__endswith=phone).first()
    if not u:
        u = U.objects.create(
            username=f"m_{phone}",
            phone=phone,
            full_name=name[:120],
            referred_by=request.user if hasattr(U, "referred_by") else None,
        )
        u.set_unusable_password()
        u.save()
    return JsonResponse({"ok": True, "id": u.id, "name": getattr(u, "full_name", name), "phone": phone})


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_khata_api(request):
    if request.method == "GET":
        entries = ERPKhataEntry.objects.filter(owner=request.user)[:100]
        balances = {}
        for e in ERPKhataEntry.objects.filter(owner=request.user):
            key = f"{e.party_type}:{e.party_name}"
            cur = balances.get(key, {"party_name": e.party_name, "party_phone": e.party_phone, "party_type": e.party_type, "balance": Decimal("0.00")})
            if e.entry_type in ("CREDIT_GIVEN", "PURCHASE_DUE"):
                cur["balance"] += e.amount
            else:
                cur["balance"] -= e.amount
            balances[key] = cur
        return JsonResponse({
            "entries": [
                {
                    "id": e.id,
                    "party_name": e.party_name,
                    "party_phone": e.party_phone,
                    "party_type": e.party_type,
                    "entry_type": e.entry_type,
                    "amount": float(e.amount),
                    "reference_no": e.reference_no,
                    "entry_date": e.entry_date.isoformat(),
                    "notes": e.notes,
                }
                for e in entries
            ],
            "balances": [
                {**v, "balance": float(v["balance"])} for v in balances.values()
            ],
        })

    if request.method == "DELETE":
        ERPKhataEntry.objects.filter(owner=request.user, pk=request.GET.get("id")).delete()
        return JsonResponse({"ok": True})

    data = _json_body(request)
    e = ERPKhataEntry.objects.create(
        owner=request.user,
        party_name=(data.get("party_name") or "").strip()[:160] or "Party",
        party_phone=(data.get("party_phone") or "").strip()[:30],
        party_type=(data.get("party_type") or "CUSTOMER").upper(),
        entry_type=(data.get("entry_type") or "CREDIT_GIVEN").upper(),
        amount=Decimal(str(data.get("amount") or 0)),
        reference_no=(data.get("reference_no") or "").strip()[:80],
        notes=(data.get("notes") or "").strip()[:255],
    )
    return JsonResponse({"ok": True, "id": e.id})


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_purchases_api(request):
    if request.method == "GET":
        rows = ERPPurchaseExpenseBill.objects.filter(owner=request.user)[:100]
        return JsonResponse({
            "purchases": [
                {
                    "id": r.id,
                    "vendor_name": r.vendor_name,
                    "vendor_gstin": r.vendor_gstin,
                    "bill_number": r.bill_number,
                    "bill_date": r.bill_date.isoformat(),
                    "taxable_amount": float(r.taxable_amount),
                    "cgst_amount": float(r.cgst_amount),
                    "sgst_amount": float(r.sgst_amount),
                    "igst_amount": float(r.igst_amount),
                    "total_amount": float(r.total_amount),
                    "itc_eligible": r.itc_eligible,
                }
                for r in rows
            ]
        })

    if request.method == "DELETE":
        ERPPurchaseExpenseBill.objects.filter(owner=request.user, pk=request.GET.get("id")).delete()
        return JsonResponse({"ok": True})

    data = _json_body(request)
    profile = get_or_create_business_profile(request.user)
    taxable = Decimal(str(data.get("taxable_amount") or 0))
    rate = Decimal(str(data.get("gst_rate") or 0))
    v_state = (data.get("vendor_state_code") or profile.state_code or "33").strip()[:4]
    split = compute_gst_split(taxable, rate, profile.state_code, v_state, "REGULAR" if data.get("vendor_gstin") else "NON_GST")
    total = taxable + split["cgst"] + split["sgst"] + split["igst"]
    r = ERPPurchaseExpenseBill.objects.create(
        owner=request.user,
        vendor_name=(data.get("vendor_name") or "Vendor").strip()[:160],
        vendor_gstin=(data.get("vendor_gstin") or "").strip().upper()[:20],
        vendor_state_code=v_state,
        bill_number=(data.get("bill_number") or f"PUR-{timezone.now().strftime('%m%d%H%M')}").strip()[:60],
        taxable_amount=taxable,
        cgst_amount=split["cgst"],
        sgst_amount=split["sgst"],
        igst_amount=split["igst"],
        total_amount=total,
        itc_eligible=bool(data.get("itc_eligible", True) and data.get("vendor_gstin")),
        serial_imei_list=(data.get("serial_imei_list") or "").strip(),
        notes=(data.get("notes") or "").strip()[:255],
    )
    return JsonResponse({"ok": True, "id": r.id, "total_amount": float(r.total_amount)})


@login_required
@require_http_methods(["GET", "POST"])
def erp_bank_rec_api(request):
    if request.method == "GET":
        lines = ERPBankStatementLine.objects.filter(owner=request.user)[:100]
        return JsonResponse({
            "lines": [
                {
                    "id": l.id,
                    "txn_date": l.txn_date.isoformat(),
                    "description": l.description,
                    "reference_no": l.reference_no,
                    "credit_amount": float(l.credit_amount),
                    "debit_amount": float(l.debit_amount),
                    "match_status": l.match_status,
                    "matched_bill": l.matched_pos_bill.bill_number if l.matched_pos_bill else "",
                }
                for l in lines
            ]
        })

    data = _json_body(request)
    csv_text = (data.get("csv_text") or "").strip()
    if not csv_text:
        return JsonResponse({"error": "Paste CSV lines (date,description,credit,debit)"}, status=400)
    reader = csv.reader(io.StringIO(csv_text))
    added = 0
    matched = 0
    for row in reader:
        if not row or len(row) < 3 or row[0].lower().startswith("date"):
            continue
        desc = row[1].strip()[:255]
        credit = Decimal(str(row[2].strip() or "0").replace(",", ""))
        debit = Decimal(str((row[3].strip() if len(row) > 3 else "0") or "0").replace(",", ""))
        bill = None
        mstatus = "UNMATCHED"
        if credit > 0:
            bill = ERPPOSBill.objects.filter(owner=request.user, status="POSTED", grand_total=credit).first()
            if bill:
                mstatus = "MATCHED"
                matched += 1
        ERPBankStatementLine.objects.create(
            owner=request.user,
            description=desc,
            credit_amount=credit,
            debit_amount=debit,
            matched_pos_bill=bill,
            match_status=mstatus,
        )
        added += 1
    return JsonResponse({"ok": True, "added": added, "matched": matched})


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_recurring_api(request):
    if request.method == "GET":
        rules = ERPRecurringInvoiceRule.objects.filter(owner=request.user)
        return JsonResponse({
            "rules": [
                {
                    "id": r.id,
                    "customer_name": r.customer_name,
                    "customer_phone": r.customer_phone,
                    "frequency": r.frequency,
                    "amount": float(r.amount),
                    "next_run_date": r.next_run_date.isoformat(),
                    "is_active": r.is_active,
                }
                for r in rules
            ]
        })

    if request.method == "DELETE":
        ERPRecurringInvoiceRule.objects.filter(owner=request.user, pk=request.GET.get("id")).delete()
        return JsonResponse({"ok": True})

    data = _json_body(request)
    r = ERPRecurringInvoiceRule.objects.create(
        owner=request.user,
        customer_name=(data.get("customer_name") or "Customer").strip()[:160],
        customer_phone=(data.get("customer_phone") or "").strip()[:30],
        customer_gstin=(data.get("customer_gstin") or "").strip().upper()[:20],
        frequency=(data.get("frequency") or "MONTHLY").upper(),
        amount=Decimal(str(data.get("amount") or 0)),
    )
    return JsonResponse({"ok": True, "id": r.id})


@login_required
def erp_gst_summary_api(request):
    summary = build_gst_returns_summary(request.user)
    if request.GET.get("download") == "1":
        resp = HttpResponse(json.dumps(summary, indent=2), content_type="application/json")
        resp["Content-Disposition"] = 'attachment; filename="brovex_gst_returns.json"'
        return resp
    return JsonResponse(summary)


@login_required
def manufacturing_workspace_view(request):
    return render(request, "finances/manufacturing_workspace.html", {})


@login_required
def purchases_portal_redirect(request):
    from django.shortcuts import redirect
    return redirect("/api/v1/finances/portal/erp/?tab=purchase&focus=1")
