import json
from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.finances.services.erp_gst_service import compute_gst_split, get_or_create_business_profile
from apps.finances.taxes.models import (
    ERPAccountLock,
    ERPDeliveryChallan,
    ERPItem,
    ERPPOSBill,
    ERPParty,
    ERPPaymentRecord,
    ERPPurchaseDocument,
    ERPPurchaseExpenseBill,
    ERPSalesDocument,
)


def _j(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return {}


def _check_lock(user, module_name, doc_date):
    locks = ERPAccountLock.objects.filter(owner=user, is_locked=True, module_name__in=["ALL", module_name])
    for lk in locks:
        if doc_date <= lk.lock_date:
            return f"Transactions locked up to {lk.lock_date} ({lk.module_name})"
    return None


def _compute_lines(items, profile, party_state):
    lines = []
    subtotal = Decimal("0.00")
    cgst = Decimal("0.00")
    sgst = Decimal("0.00")
    igst = Decimal("0.00")
    for row in items or []:
        qty = Decimal(str(row.get("qty") or 1))
        rate = Decimal(str(row.get("rate") or row.get("price") or 0))
        disc = Decimal(str(row.get("discount") or 0))
        gst_rate = Decimal(str(row.get("gst_rate") or 0))
        taxable = max(Decimal("0.00"), (qty * rate) - disc).quantize(Decimal("0.01"))
        sp = compute_gst_split(taxable, gst_rate, profile.state_code, party_state, profile.tax_regime)
        subtotal += taxable
        cgst += sp["cgst"]
        sgst += sp["sgst"]
        igst += sp["igst"]
        lines.append({
            "item_id": row.get("item_id"),
            "name": (row.get("name") or "Item")[:160],
            "hsn": (row.get("hsn") or "")[:20],
            "qty": float(qty),
            "rate": float(rate),
            "discount": float(disc),
            "gst_rate": 0.0 if profile.tax_regime in ("NON_GST", "COMPOSITION") else float(gst_rate),
            "taxable": float(taxable),
            "cgst": float(sp["cgst"]),
            "sgst": float(sp["sgst"]),
            "igst": float(sp["igst"]),
            "total": float(taxable + sp["cgst"] + sp["sgst"] + sp["igst"]),
        })
    return lines, subtotal, cgst, sgst, igst


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_parties_api(request):
    if request.method == "GET":
        q = (request.GET.get("q") or "").strip()
        qs = ERPParty.objects.filter(owner=request.user)
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(phone__icontains=q) | Q(gstin__icontains=q))
        out = []
        for p in qs[:100]:
            inv_agg = ERPSalesDocument.objects.filter(
                owner=request.user, party=p, doc_type__in=["INVOICE", "BILL_OF_SUPPLY"]
            ).exclude(status="CANCELLED").aggregate(gt=Sum("grand_total"), paid=Sum("amount_paid"))
            pur_agg = ERPPurchaseDocument.objects.filter(
                owner=request.user, party=p, doc_type__in=["BILL", "EXPENSE", "BILL_OF_ENTRY"]
            ).aggregate(gt=Sum("grand_total"), paid=Sum("amount_paid"))
            receivable = (inv_agg["gt"] or Decimal("0")) - (inv_agg["paid"] or Decimal("0"))
            payable = (pur_agg["gt"] or Decimal("0")) - (pur_agg["paid"] or Decimal("0"))
            out.append({
                "id": p.id,
                "name": p.name,
                "party_role": p.party_role,
                "phone": p.phone,
                "email": p.email,
                "gstin": p.gstin,
                "gst_treatment": p.gst_treatment,
                "place_of_supply": p.place_of_supply,
                "is_msme": p.is_msme,
                "udyam_number": p.udyam_number,
                "tds_section": p.tds_section,
                "tds_rate": float(p.tds_rate),
                "payment_terms_days": p.payment_terms_days,
                "credit_limit": float(p.credit_limit),
                "receivable": float(max(Decimal("0"), receivable)),
                "payable": float(max(Decimal("0"), payable)),
                "net_balance": float(receivable - payable),
            })
        return JsonResponse({"parties": out})

    if request.method == "DELETE":
        ERPParty.objects.filter(owner=request.user, pk=request.GET.get("id")).delete()
        return JsonResponse({"ok": True})

    d = _j(request)
    if d.get("action") == "netting":
        party = get_object_or_404(ERPParty, owner=request.user, pk=d.get("party_id"))
        amt = Decimal(str(d.get("amount") or 0))
        if amt <= 0:
            return JsonResponse({"error": "Netting amount must be positive"}, status=400)
        with transaction.atomic():
            rem_r = amt
            for inv in ERPSalesDocument.objects.filter(
                owner=request.user, party=party, doc_type__in=["INVOICE", "BILL_OF_SUPPLY"]
            ).exclude(status__in=["PAID", "CANCELLED"]).order_by("doc_date"):
                due = inv.grand_total - inv.amount_paid
                if due <= 0 or rem_r <= 0:
                    continue
                take = min(due, rem_r)
                inv.amount_paid += take
                inv.status = "PAID" if inv.amount_paid >= inv.grand_total else "PARTIAL"
                inv.save(update_fields=["amount_paid", "status"])
                rem_r -= take
            rem_p = amt
            for bill in ERPPurchaseDocument.objects.filter(
                owner=request.user, party=party, doc_type__in=["BILL", "EXPENSE", "BILL_OF_ENTRY"]
            ).exclude(status="PAID").order_by("doc_date"):
                due = bill.grand_total - bill.amount_paid
                if due <= 0 or rem_p <= 0:
                    continue
                take = min(due, rem_p)
                bill.amount_paid += take
                bill.status = "PAID" if bill.amount_paid >= bill.grand_total else "PARTIAL"
                bill.save(update_fields=["amount_paid", "status"])
                rem_p -= take
            ERPPaymentRecord.objects.create(
                owner=request.user, payment_direction="RECEIVED", party=party, party_name=party.name,
                payment_mode="NETTING", amount=amt, notes="Unified Party Receivable/Payable Netting",
            )
        return JsonResponse({"ok": True, "netted": float(amt)})

    name = (d.get("name") or "").strip()
    if not name:
        return JsonResponse({"error": "Party name required"}, status=400)
    gstin = (d.get("gstin") or "").strip().upper()[:20]
    vals = dict(
        name=name[:160],
        party_role=(d.get("party_role") or "BOTH").upper(),
        phone=(d.get("phone") or "").strip()[:30],
        email=(d.get("email") or "").strip(),
        gstin=gstin,
        gst_treatment=(d.get("gst_treatment") or ("REGULAR" if gstin else "UNREGISTERED")).upper(),
        place_of_supply=(d.get("place_of_supply") or (gstin[:2] if len(gstin) >= 2 else "33")).strip()[:4],
        is_msme=bool(d.get("is_msme", False)),
        udyam_number=(d.get("udyam_number") or "").strip()[:40],
        tds_section=(d.get("tds_section") or "").strip()[:16],
        tds_rate=Decimal(str(d.get("tds_rate") or 0)),
        payment_terms_days=int(d.get("payment_terms_days") or 30),
        credit_limit=Decimal(str(d.get("credit_limit") or 0)),
    )
    edit_id = d.get("id")
    if edit_id:
        p = get_object_or_404(ERPParty, owner=request.user, pk=edit_id)
        for k, v in vals.items():
            setattr(p, k, v)
        p.save()
        return JsonResponse({"ok": True, "id": p.id, "name": p.name, "updated": True})
    p = ERPParty.objects.create(owner=request.user, **vals)
    return JsonResponse({"ok": True, "id": p.id, "name": p.name, "created": True})


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_sales_docs_api(request):
    if request.method == "GET":
        dt = (request.GET.get("doc_type") or "").strip().upper()
        qs = ERPSalesDocument.objects.filter(owner=request.user)
        if dt:
            qs = qs.filter(doc_type=dt)
        return JsonResponse({
            "docs": [
                {
                    "id": x.id, "doc_type": x.doc_type, "doc_number": x.doc_number,
                    "party_name": x.party_name, "party_gstin": x.party_gstin,
                    "doc_date": x.doc_date.isoformat(),
                    "due_date": x.due_date.isoformat() if x.due_date else "",
                    "grand_total": float(x.grand_total), "amount_paid": float(x.amount_paid),
                    "balance": float(max(Decimal("0"), x.grand_total - x.amount_paid)),
                    "status": x.status, "eway_bill_no": x.eway_bill_no,
                    "print_url": f"/api/v1/finances/erp/sales-docs/{x.id}/print/",
                }
                for x in qs[:100]
            ]
        })

    if request.method == "DELETE":
        ERPSalesDocument.objects.filter(owner=request.user, pk=request.GET.get("id")).delete()
        return JsonResponse({"ok": True})

    d = _j(request)
    profile = get_or_create_business_profile(request.user)
    if d.get("action") == "convert":
        src = get_object_or_404(ERPSalesDocument, owner=request.user, pk=d.get("id"))
        target_type = (d.get("target_type") or ("BILL_OF_SUPPLY" if profile.tax_regime in ("NON_GST", "COMPOSITION") else "INVOICE")).upper()
        seq = ERPSalesDocument.objects.filter(owner=request.user, doc_type=target_type).count() + 1
        prefix = {"SALES_ORDER": "SO", "INVOICE": "INV", "BILL_OF_SUPPLY": "BOS", "CREDIT_NOTE": "CN"}.get(target_type, "DOC")
        new_doc = ERPSalesDocument.objects.create(
            owner=request.user, doc_type=target_type, doc_number=f"{prefix}-U{request.user.id}-{seq:04d}",
            party=src.party, party_name=src.party_name, party_gstin=src.party_gstin,
            place_of_supply=src.place_of_supply, source_doc=src, items_json=src.items_json,
            subtotal=src.subtotal, cgst_total=src.cgst_total, sgst_total=src.sgst_total,
            igst_total=src.igst_total, grand_total=src.grand_total, status="SENT",
        )
        src.status = "CONVERTED"
        src.save(update_fields=["status"])
        return JsonResponse({"ok": True, "id": new_doc.id, "doc_number": new_doc.doc_number})

    if d.get("action") == "eway_json":
        doc = get_object_or_404(ERPSalesDocument, owner=request.user, pk=d.get("id"))
        payload = {
            "supplyType": "O", "subSupplyType": "1", "docType": "INV",
            "docNo": doc.doc_number, "docDate": doc.doc_date.strftime("%d/%m/%Y"),
            "fromGstin": profile.gstin, "fromTrdName": profile.business_name,
            "toGstin": doc.party_gstin or "URP", "toTrdName": doc.party_name,
            "totInvValue": float(doc.grand_total), "totalValue": float(doc.subtotal),
            "cgstValue": float(doc.cgst_total), "sgstValue": float(doc.sgst_total), "igstValue": float(doc.igst_total),
            "transporterId": d.get("transporter_id", ""), "vehicleNo": d.get("vehicle_no", ""),
            "transDistance": int(d.get("distance_km") or 50),
        }
        return JsonResponse({"ok": True, "eway_payload": payload})

    doc_type = (d.get("doc_type") or "INVOICE").upper()
    if doc_type == "INVOICE" and profile.tax_regime in ("NON_GST", "COMPOSITION"):
        doc_type = "BILL_OF_SUPPLY"
    lock_err = _check_lock(request.user, "SALES", timezone.localdate())
    if lock_err:
        return JsonResponse({"error": lock_err}, status=400)

    party = ERPParty.objects.filter(owner=request.user, pk=d.get("party_id")).first() if d.get("party_id") else None
    p_name = party.name if party else (d.get("party_name") or "Customer").strip()[:160]
    p_gstin = party.gstin if party else (d.get("party_gstin") or "").strip().upper()[:20]
    pos = party.place_of_supply if party else (d.get("place_of_supply") or profile.state_code or "33")
    lines, sub, cgst, sgst, igst = _compute_lines(d.get("items") or [], profile, pos)
    if not lines:
        return JsonResponse({"error": "Add at least one line item"}, status=400)
    grand = sub + cgst + sgst + igst
    seq = ERPSalesDocument.objects.filter(owner=request.user, doc_type=doc_type).count() + 1
    prefix = {"QUOTE": "QT", "SALES_ORDER": "SO", "INVOICE": "INV", "BILL_OF_SUPPLY": "BOS", "RETAINER": "RET", "CREDIT_NOTE": "CN"}.get(doc_type, "DOC")
    doc = ERPSalesDocument.objects.create(
        owner=request.user, doc_type=doc_type, doc_number=f"{prefix}-U{request.user.id}-{seq:04d}",
        party=party, party_name=p_name, party_gstin=p_gstin, place_of_supply=pos,
        due_date=timezone.localdate() + timedelta(days=party.payment_terms_days if party else 30),
        items_json=lines, subtotal=sub, cgst_total=cgst, sgst_total=sgst, igst_total=igst,
        grand_total=grand, status="SENT", notes=(d.get("notes") or "").strip(),
    )
    if doc_type in ("INVOICE", "BILL_OF_SUPPLY"):
        for ln in lines:
            if ln.get("item_id"):
                it = ERPItem.objects.filter(owner=request.user, pk=ln["item_id"], is_service=False).first()
                if it:
                    it.stock_qty = max(Decimal("0"), it.stock_qty - Decimal(str(ln["qty"])))
                    it.save(update_fields=["stock_qty"])
    return JsonResponse({"ok": True, "id": doc.id, "doc_number": doc.doc_number, "grand_total": float(grand)})


@login_required
@login_required
def erp_challan_print_view(request, pk):
    dc = get_object_or_404(ERPDeliveryChallan, owner=request.user, pk=pk)
    profile = get_or_create_business_profile(request.user)
    hide_price = request.GET.get("hide_price") == "1"
    qr_payload = f"BROVEX-DC|{dc.dc_number}|{dc.party_name}|{dc.dc_date}|VAL:{dc.total_value}"
    return render(request, "finances/erp_challan_print.html", {
        "dc": dc, "profile": profile, "hide_price": hide_price, "qr_payload": qr_payload,
    })


def erp_sales_doc_print_view(request, pk):
    doc = get_object_or_404(ERPSalesDocument, owner=request.user, pk=pk)
    profile = get_or_create_business_profile(request.user)
    service_notes = []
    try:
        from apps.catalogs.core_catalogs.models import CoreCatalogProfile
        _cf = {f.name for f in CoreCatalogProfile._meta.get_fields()}
        _okw = {k: request.user for k in ("owner", "seller", "user", "created_by") if k in _cf}
        _okw = dict([next(iter(_okw.items()))]) if _okw else {}
        _nf = "title" if "title" in _cf else ("name" if "name" in _cf else None)
        if _nf:
            for _ln in (getattr(doc, "items_json", None) or []):
                _in = (_ln.get("name") or "").strip()
                if not _in:
                    continue
                _cat = CoreCatalogProfile.objects.filter(**_okw, **{f"{_nf}__iexact": _in}).first()
                if not _cat:
                    continue
                _wm = int(getattr(_cat, "warranty_months", 0) or 0)
                _hb = (getattr(_cat, "service_handled_by", "SELF") or "SELF").upper()
                if _hb == "THIRD_PARTY":
                    _pn = (getattr(_cat, "service_provider_name", "") or "Authorized Brand Service").strip()
                    _pp = (getattr(_cat, "service_provider_phone", "") or "").strip()
                    _txt = f"{_in}: Service/Warranty by {_pn}" + (f" ({_pp})" if _pp else "")
                    if _wm:
                        _txt += f" — {_wm} Months Warranty"
                    service_notes.append(_txt)
                elif _wm or getattr(_cat, "requires_installation_service", False):
                    _parts = []
                    if _wm:
                        _parts.append(f"{_wm} Months Warranty")
                    if getattr(_cat, "requires_installation_service", False) and _hb == "SELF":
                        _parts.append("In-House Installation")
                    if _parts:
                        service_notes.append(f"{_in}: " + " | ".join(_parts))
    except Exception:
        pass
    return render(request, "finances/erp_doc_print.html", {"doc": doc, "profile": profile, "service_notes": service_notes})


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_challans_api(request):
    if request.method == "GET":
        qs = ERPDeliveryChallan.objects.filter(owner=request.user)[:100]
        return JsonResponse({
            "challans": [
                {
                    "id": c.id, "dc_direction": c.dc_direction, "dc_type": c.dc_type,
                    "dc_number": c.dc_number, "party_name": c.party_name,
                    "dc_date": c.dc_date.isoformat(), "total_value": float(c.total_value),
                    "vehicle_no": c.vehicle_no, "status": c.status,
                    "items_json": c.items_json or [],
                }
                for c in qs
            ]
        })

    if request.method == "DELETE":
        ERPDeliveryChallan.objects.filter(owner=request.user, pk=request.GET.get("id")).delete()
        return JsonResponse({"ok": True})

    d = _j(request)
    profile = get_or_create_business_profile(request.user)
    action = d.get("action")

    if action == "mark_returned":
        dc = get_object_or_404(ERPDeliveryChallan, owner=request.user, pk=d.get("id"))
        return_qtys = d.get("return_qtys") or {}
        if dc.status != "RETURNED":
            all_settled = True
            updated_lines = []
            for idx, ln in enumerate(dc.items_json or []):
                qty = Decimal(str(ln.get("qty") or 0))
                ret_prev = Decimal(str(ln.get("returned_qty") or 0))
                inv_prev = Decimal(str(ln.get("invoiced_qty") or 0))
                pending = max(Decimal("0"), qty - ret_prev - inv_prev)
                req_ret = Decimal(str(return_qtys.get(str(idx), pending))) if return_qtys else pending
                actual_ret = min(pending, max(Decimal("0"), req_ret))
                if actual_ret > 0 and ln.get("item_id"):
                    it = ERPItem.objects.filter(owner=request.user, pk=ln["item_id"], is_service=False).first()
                    if it and dc.dc_direction == "OUTWARD":
                        it.stock_qty += actual_ret
                        it.save(update_fields=["stock_qty"])
                new_ret = ret_prev + actual_ret
                if (qty - new_ret - inv_prev) > 0:
                    all_settled = False
                ln["returned_qty"] = float(new_ret)
                updated_lines.append(ln)
            dc.items_json = updated_lines
            dc.status = "RETURNED" if all_settled else "PARTIAL"
            dc.save(update_fields=["items_json", "status"])
        return JsonResponse({"ok": True, "status": dc.status})

    if action in ("convert_to_quote", "convert_to_sales_order"):
        dc = get_object_or_404(ERPDeliveryChallan, owner=request.user, pk=d.get("id"))
        target_type = "QUOTE" if action == "convert_to_quote" else "SALES_ORDER"
        pos = dc.party.place_of_supply if dc.party else profile.state_code
        lines, sub, cgst, sgst, igst = _compute_lines(dc.items_json or [], profile, pos)
        seq = ERPSalesDocument.objects.filter(owner=request.user, doc_type=target_type).count() + 1
        prefix = "QT" if target_type == "QUOTE" else "SO"
        doc = ERPSalesDocument.objects.create(
            owner=request.user, doc_type=target_type, doc_number=f"{prefix}-U{request.user.id}-{seq:04d}",
            party=dc.party, party_name=dc.party_name,
            party_gstin=dc.party.gstin if dc.party else "",
            place_of_supply=pos, items_json=lines, subtotal=sub,
            cgst_total=cgst, sgst_total=sgst, igst_total=igst,
            grand_total=sub + cgst + sgst + igst, status="APPROVED",
            notes=f"Converted from Sample/Test DC: {dc.dc_number}",
        )
        dc.status = f"CONVERTED_TO_{target_type}"
        dc.converted_invoice = doc
        dc.save(update_fields=["status", "converted_invoice"])
        return JsonResponse({"ok": True, "doc_id": doc.id, "doc_number": doc.doc_number, "doc_type": target_type})

    if action == "convert_to_invoice":
        ids = d.get("challan_ids") or ([d.get("id")] if d.get("id") else [])
        dcs = list(ERPDeliveryChallan.objects.filter(owner=request.user, pk__in=ids))
        if not dcs:
            return JsonResponse({"error": "Select at least one Delivery Challan"}, status=400)
        all_items = []
        for dc in dcs:
            for ln in (dc.items_json or []):
                qty = Decimal(str(ln.get("qty") or 0))
                ret_prev = Decimal(str(ln.get("returned_qty") or 0))
                inv_prev = Decimal(str(ln.get("invoiced_qty") or 0))
                billable = max(Decimal("0"), qty - ret_prev - inv_prev)
                if billable > 0:
                    ln_copy = dict(ln)
                    ln_copy["qty"] = float(billable)
                    all_items.append(ln_copy)
                    ln["invoiced_qty"] = float(inv_prev + billable)
        if not all_items:
            return JsonResponse({"error": "No pending billable quantity on selected DC(s)"}, status=400)
        first = dcs[0]
        pos = first.party.place_of_supply if first.party else profile.state_code
        lines, sub, cgst, sgst, igst = _compute_lines(all_items, profile, pos)
        inv_type = "BILL_OF_SUPPLY" if profile.tax_regime in ("NON_GST", "COMPOSITION") else "INVOICE"
        seq = ERPSalesDocument.objects.filter(owner=request.user, doc_type=inv_type).count() + 1
        prefix = "BOS" if inv_type == "BILL_OF_SUPPLY" else "INV"
        inv = ERPSalesDocument.objects.create(
            owner=request.user, doc_type=inv_type, doc_number=f"{prefix}-U{request.user.id}-{seq:04d}",
            party=first.party, party_name=first.party_name,
            party_gstin=first.party.gstin if first.party else "",
            place_of_supply=pos, items_json=lines, subtotal=sub,
            cgst_total=cgst, sgst_total=sgst, igst_total=igst,
            grand_total=sub + cgst + sgst + igst, status="SENT",
            notes=f"Consolidated from DCs (1x stock): {', '.join(x.dc_number for x in dcs)}",
        )
        for dc in dcs:
            dc.status = "CONVERTED_TO_INVOICE"
            dc.converted_invoice = inv
            dc.save(update_fields=["items_json", "status", "converted_invoice"])
        return JsonResponse({"ok": True, "invoice_id": inv.id, "doc_number": inv.doc_number})

    party = ERPParty.objects.filter(owner=request.user, pk=d.get("party_id")).first() if d.get("party_id") else None
    direction = (d.get("dc_direction") or "OUTWARD").upper()
    dc_type = (d.get("dc_type") or "SAMPLE_TEST_RETURNABLE").upper()
    items = d.get("items") or []
    total_val = Decimal("0.00")
    clean_items = []
    for row in items:
        qty = Decimal(str(row.get("qty") or 1))
        rate = Decimal(str(row.get("rate") or 0))
        total_val += qty * rate
        item_id = row.get("item_id")
        if item_id:
            it = ERPItem.objects.filter(owner=request.user, pk=item_id, is_service=False).first()
            if it:
                if direction == "OUTWARD":
                    it.stock_qty = max(Decimal("0"), it.stock_qty - qty)
                else:
                    it.stock_qty += qty
                it.save(update_fields=["stock_qty"])
        clean_items.append({
            "item_id": item_id, "name": (row.get("name") or "Item")[:160],
            "qty": float(qty), "invoiced_qty": 0.0, "returned_qty": 0.0,
            "rate": float(rate), "gst_rate": float(row.get("gst_rate") or 5),
        })

    seq = ERPDeliveryChallan.objects.filter(owner=request.user).count() + 1
    prefix = "DC-IN" if direction == "INWARD" else ("DC-SMP" if dc_type == "SAMPLE_TEST_RETURNABLE" else "DC-OUT")
    dc = ERPDeliveryChallan.objects.create(
        owner=request.user, dc_direction=direction, dc_type=dc_type,
        dc_number=f"{prefix}-U{request.user.id}-{seq:04d}",
        party=party, party_name=party.name if party else (d.get("party_name") or "Party")[:160],
        items_json=clean_items, total_value=total_val,
        vehicle_no=(d.get("vehicle_no") or "").strip()[:40],
        transporter=(d.get("transporter") or "").strip()[:120],
        notes=(d.get("notes") or "").strip(),
    )
    return JsonResponse({"ok": True, "id": dc.id, "dc_number": dc.dc_number})

@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def erp_purchase_docs_api(request):
    if request.method == "GET":
        dt = (request.GET.get("doc_type") or "").strip().upper()
        qs = ERPPurchaseDocument.objects.filter(owner=request.user)
        if dt:
            qs = qs.filter(doc_type=dt)
        today = timezone.localdate()
        return JsonResponse({
            "docs": [
                {
                    "id": x.id, "doc_type": x.doc_type, "doc_number": x.doc_number,
                    "party_name": x.party_name, "party_gstin": x.party_gstin,
                    "doc_date": x.doc_date.isoformat(),
                    "subtotal": float(x.subtotal), "tds_amount": float(x.tds_amount),
                    "grand_total": float(x.grand_total), "amount_paid": float(x.amount_paid),
                    "balance": float(max(Decimal("0"), x.grand_total - x.amount_paid)),
                    "itc_eligible": x.itc_eligible, "gstr2b_status": x.gstr2b_status,
                    "status": x.status,
                    "msme_overdue": bool(x.party and x.party.is_msme and x.status != "PAID" and (today - x.doc_date).days > 45),
                }
                for x in qs[:100]
            ]
        })

    if request.method == "DELETE":
        ERPPurchaseDocument.objects.filter(owner=request.user, pk=request.GET.get("id")).delete()
        return JsonResponse({"ok": True})

    d = _j(request)
    profile = get_or_create_business_profile(request.user)
    if d.get("action") == "convert_po_to_bill":
        po = get_object_or_404(ERPPurchaseDocument, owner=request.user, pk=d.get("id"), doc_type="PO")
        seq = ERPPurchaseDocument.objects.filter(owner=request.user, doc_type="BILL").count() + 1
        bill = ERPPurchaseDocument.objects.create(
            owner=request.user, doc_type="BILL", doc_number=f"BILL-U{request.user.id}-{seq:04d}",
            party=po.party, party_name=po.party_name, party_gstin=po.party_gstin,
            place_of_supply=po.place_of_supply, source_po=po, items_json=po.items_json,
            subtotal=po.subtotal, cgst_total=po.cgst_total, sgst_total=po.sgst_total,
            igst_total=po.igst_total, tds_amount=po.tds_amount, grand_total=po.grand_total,
            itc_eligible=bool(po.party_gstin), status="OPEN",
        )
        po.status = "CONVERTED"
        po.save(update_fields=["status"])
        return JsonResponse({"ok": True, "bill_id": bill.id, "doc_number": bill.doc_number})

    if d.get("action") == "apply_vendor_credit":
        vc = get_object_or_404(ERPPurchaseDocument, owner=request.user, pk=d.get("credit_id"), doc_type="VENDOR_CREDIT")
        bill = get_object_or_404(ERPPurchaseDocument, owner=request.user, pk=d.get("bill_id"), doc_type="BILL")
        avail = vc.grand_total - vc.amount_paid
        due = bill.grand_total - bill.amount_paid
        apply_amt = min(avail, due)
        if apply_amt <= 0:
            return JsonResponse({"error": "No balance to apply"}, status=400)
        bill.amount_paid += apply_amt
        bill.status = "PAID" if bill.amount_paid >= bill.grand_total else "PARTIAL"
        bill.save(update_fields=["amount_paid", "status"])
        vc.amount_paid += apply_amt
        vc.status = "APPLIED" if vc.amount_paid >= vc.grand_total else "OPEN"
        vc.save(update_fields=["amount_paid", "status"])
        return JsonResponse({"ok": True, "applied": float(apply_amt)})

    if d.get("action") == "gstr2b_reconcile":
        rows = d.get("gstr2b_rows") or []
        by_key = {(str(r.get("ctin", "")).upper(), str(r.get("inum", "")).upper()): Decimal(str(r.get("val") or 0)) for r in rows}
        matched = 0
        mismatch = 0
        for b in ERPPurchaseDocument.objects.filter(owner=request.user, doc_type__in=["BILL", "BILL_OF_ENTRY"]):
            k = (b.party_gstin.upper(), b.doc_number.upper())
            if k in by_key:
                if abs(by_key[k] - b.grand_total) <= Decimal("2.00"):
                    b.gstr2b_status = "MATCHED"
                    matched += 1
                else:
                    b.gstr2b_status = "MISMATCH"
                    mismatch += 1
            else:
                b.gstr2b_status = "MISSING"
            b.save(update_fields=["gstr2b_status"])
        return JsonResponse({"ok": True, "matched": matched, "mismatch": mismatch})

    lock_err = _check_lock(request.user, "PURCHASES", timezone.localdate())
    if lock_err:
        return JsonResponse({"error": lock_err}, status=400)

    doc_type = (d.get("doc_type") or "BILL").upper()
    party = ERPParty.objects.filter(owner=request.user, pk=d.get("party_id")).first() if d.get("party_id") else None
    p_name = party.name if party else (d.get("party_name") or "Vendor").strip()[:160]
    p_gstin = party.gstin if party else (d.get("party_gstin") or "").strip().upper()[:20]
    pos = party.place_of_supply if party else (d.get("place_of_supply") or profile.state_code or "33")
    # Use vendor GST treatment for input tax calculation
    temp_profile = type("P", (), {"state_code": profile.state_code, "tax_regime": "REGULAR" if p_gstin else "NON_GST"})()
    lines, sub, cgst, sgst, igst = _compute_lines(d.get("items") or [], temp_profile, pos)
    if not lines:
        return JsonResponse({"error": "Add at least one line item"}, status=400)
    tds_rate = Decimal(str(d.get("tds_rate") if d.get("tds_rate") is not None else (party.tds_rate if party else 0)))
    tds_amt = (sub * tds_rate / Decimal("100")).quantize(Decimal("0.01")) if tds_rate > 0 else Decimal("0.00")
    grand = max(Decimal("0.00"), sub + cgst + sgst + igst - tds_amt)
    seq = ERPPurchaseDocument.objects.filter(owner=request.user, doc_type=doc_type).count() + 1
    prefix = {"PO": "PO", "BILL": "BILL", "EXPENSE": "EXP", "VENDOR_CREDIT": "DN", "BILL_OF_ENTRY": "BOE"}.get(doc_type, "PUR")
    doc_no = (d.get("doc_number") or f"{prefix}-U{request.user.id}-{seq:04d}").strip()[:40]
    doc = ERPPurchaseDocument.objects.create(
        owner=request.user, doc_type=doc_type, doc_number=doc_no,
        party=party, party_name=p_name, party_gstin=p_gstin, place_of_supply=pos,
        items_json=lines, subtotal=sub, cgst_total=cgst, sgst_total=sgst, igst_total=igst,
        tds_amount=tds_amt, grand_total=grand, itc_eligible=bool(p_gstin), status="OPEN",
        notes=(d.get("notes") or "").strip(),
    )
    if doc_type in ("BILL", "BILL_OF_ENTRY"):
        for ln in lines:
            if ln.get("item_id"):
                it = ERPItem.objects.filter(owner=request.user, pk=ln["item_id"], is_service=False).first()
                if it:
                    it.stock_qty += Decimal(str(ln["qty"]))
                    it.save(update_fields=["stock_qty"])
    return JsonResponse({"ok": True, "id": doc.id, "doc_number": doc.doc_number, "grand_total": float(grand), "tds_amount": float(tds_amt)})


@login_required
@require_http_methods(["GET", "POST"])
def erp_payments_api(request):
    if request.method == "GET":
        rows = ERPPaymentRecord.objects.filter(owner=request.user)[:100]
        return JsonResponse({
            "payments": [
                {
                    "id": r.id, "payment_direction": r.payment_direction, "party_name": r.party_name,
                    "payment_date": r.payment_date.isoformat(), "payment_mode": r.payment_mode,
                    "amount": float(r.amount), "tds_deducted": float(r.tds_deducted),
                    "reference_no": r.reference_no,
                }
                for r in rows
            ]
        })

    d = _j(request)
    direction = (d.get("payment_direction") or "RECEIVED").upper()
    amt = Decimal(str(d.get("amount") or 0))
    tds = Decimal(str(d.get("tds_deducted") or 0))
    if amt <= 0:
        return JsonResponse({"error": "Payment amount must be positive"}, status=400)
    party = ERPParty.objects.filter(owner=request.user, pk=d.get("party_id")).first() if d.get("party_id") else None
    s_doc = ERPSalesDocument.objects.filter(owner=request.user, pk=d.get("sales_doc_id")).first() if d.get("sales_doc_id") else None
    p_doc = ERPPurchaseDocument.objects.filter(owner=request.user, pk=d.get("purchase_doc_id")).first() if d.get("purchase_doc_id") else None
    with transaction.atomic():
        if s_doc:
            s_doc.amount_paid += amt + tds
            s_doc.status = "PAID" if s_doc.amount_paid >= s_doc.grand_total else "PARTIAL"
            s_doc.save(update_fields=["amount_paid", "status"])
        if p_doc:
            p_doc.amount_paid += amt + tds
            p_doc.status = "PAID" if p_doc.amount_paid >= p_doc.grand_total else "PARTIAL"
            p_doc.save(update_fields=["amount_paid", "status"])
        rec = ERPPaymentRecord.objects.create(
            owner=request.user, payment_direction=direction, party=party,
            party_name=party.name if party else (d.get("party_name") or (s_doc.party_name if s_doc else (p_doc.party_name if p_doc else "Party"))),
            payment_mode=(d.get("payment_mode") or "UPI").upper(),
            reference_no=(d.get("reference_no") or "").strip()[:80],
            amount=amt, tds_deducted=tds, sales_doc=s_doc, purchase_doc=p_doc,
            notes=(d.get("notes") or "").strip()[:255],
        )
    return JsonResponse({"ok": True, "id": rec.id})


@login_required
@require_http_methods(["GET", "POST"])
def erp_locks_api(request):
    if request.method == "GET":
        return JsonResponse({
            "locks": [
                {"module_name": l.module_name, "lock_date": l.lock_date.isoformat(), "reason": l.reason, "is_locked": l.is_locked}
                for l in ERPAccountLock.objects.filter(owner=request.user)
            ]
        })
    d = _j(request)
    lk, _ = ERPAccountLock.objects.update_or_create(
        owner=request.user,
        module_name=(d.get("module_name") or "ALL").upper(),
        defaults={"lock_date": d.get("lock_date") or timezone.localdate(), "reason": (d.get("reason") or "")[:255], "is_locked": bool(d.get("is_locked", True))},
    )
    return JsonResponse({"ok": True, "module_name": lk.module_name, "is_locked": lk.is_locked})


@login_required
def erp_reports_api(request):
    today = timezone.localdate()
    ar_buckets = {"0_30": 0.0, "31_45": 0.0, "45_plus": 0.0}
    ap_buckets = {"0_30": 0.0, "31_45": 0.0, "45_plus": 0.0}
    msme_alerts = []
    for inv in ERPSalesDocument.objects.filter(owner=request.user, doc_type__in=["INVOICE", "BILL_OF_SUPPLY"]).exclude(status__in=["PAID", "CANCELLED"]):
        due = float(max(Decimal("0"), inv.grand_total - inv.amount_paid))
        days = (today - inv.doc_date).days
        ar_buckets["0_30" if days <= 30 else ("31_45" if days <= 45 else "45_plus")] += due
    for b in ERPPurchaseDocument.objects.filter(owner=request.user, doc_type__in=["BILL", "EXPENSE", "BILL_OF_ENTRY"]).exclude(status="PAID"):
        due = float(max(Decimal("0"), b.grand_total - b.amount_paid))
        days = (today - b.doc_date).days
        ap_buckets["0_30" if days <= 30 else ("31_45" if days <= 45 else "45_plus")] += due
        if b.party and b.party.is_msme and days > 45 and due > 0:
            msme_alerts.append({"doc_number": b.doc_number, "party_name": b.party_name, "days": days, "due": due})

    pos_sales = float(ERPPOSBill.objects.filter(owner=request.user, status="POSTED").aggregate(s=Sum("subtotal"))["s"] or 0)
    inv_sales = float(ERPSalesDocument.objects.filter(owner=request.user, doc_type__in=["INVOICE", "BILL_OF_SUPPLY"]).exclude(status="CANCELLED").aggregate(s=Sum("subtotal"))["s"] or 0)
    pur_exp = float(ERPPurchaseDocument.objects.filter(owner=request.user, doc_type__in=["BILL", "EXPENSE", "BILL_OF_ENTRY"]).aggregate(s=Sum("subtotal"))["s"] or 0)
    tds_total = float(ERPPurchaseDocument.objects.filter(owner=request.user).aggregate(s=Sum("tds_amount"))["s"] or 0)
    return JsonResponse({
        "ar_ageing": ar_buckets,
        "ap_ageing": ap_buckets,
        "msme_45d_alerts": msme_alerts,
        "pnl": {"revenue": pos_sales + inv_sales, "purchases_expenses": pur_exp, "gross_profit": (pos_sales + inv_sales) - pur_exp},
        "tds_payable": tds_total,
    })
