import json
from datetime import date
from decimal import Decimal
from django.apps import apps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from apps.purchases.permissions import can_access_purchases


def _dec(val, default="0.00"):
    try:
        if val in (None, ""):
            return Decimal(default)
        return Decimal(str(val))
    except Exception:
        return Decimal(default)


@login_required
def purchase_workspace_view(request):
    if not can_access_purchases(request.user):
        raise PermissionDenied("Purchase access required.")
    from apps.finances.services.overview_insights_service import get_purchase_insights
    return render(request, "purchases/purchase_workspace.html", {
        "focus_doc": (request.GET.get("doc") or "").strip().upper(),
        "insights": get_purchase_insights(request.user),
    })


@csrf_exempt
@login_required
def purchase_docs_api(request):
    if not can_access_purchases(request.user):
        return JsonResponse({"ok": False, "error": "Purchase access required"}, status=403)
    user = request.user
    ERPPurchaseDocument = apps.get_model("taxes", "ERPPurchaseDocument")
    ERPItem = apps.get_model("taxes", "ERPItem")
    ERPParty = apps.get_model("taxes", "ERPParty")
    OrderProfile = None
    try:
        OrderProfile = apps.get_model("orders", "OrderProfile")
    except Exception:
        OrderProfile = None

    if request.method == "GET":
        docs = []
        for d in ERPPurchaseDocument.objects.filter(owner=user).order_by("-id")[:200]:
            docs.append({
                "id": d.id,
                "source": "PURCHASE",
                "doc_number": getattr(d, "doc_number", f"PD-{d.id}"),
                "doc_type": getattr(d, "doc_type", "PO"),
                "party_name": getattr(d, "party_name", "") or "Vendor",
                "doc_date": str(getattr(d, "doc_date", "") or ""),
                "grand_total": float(getattr(d, "grand_total", 0) or 0),
                "status": getattr(d, "status", "OPEN"),
            })
        online_orders = []
        if OrderProfile is not None:
            try:
                for o in OrderProfile.objects.filter(user=user).order_by("-id")[:100]:
                    online_orders.append({
                        "id": o.id,
                        "source": "ONLINE_ORDER",
                        "doc_number": getattr(o, "order_number", f"ORD-{o.id}"),
                        "doc_type": "ONLINE_ORDER",
                        "party_name": "Brovex Marketplace",
                        "doc_date": str(getattr(o, "created_at", ""))[:10],
                        "grand_total": float(getattr(o, "total_amount", 0) or 0),
                        "status": str(getattr(o, "status", "PLACED")).upper(),
                    })
            except Exception:
                pass
        items = [
            {"id": str(i.id), "source": "ERP", "name": f"[ERP] {i.name}", "raw_name": i.name, "sku": i.sku, "hsn_code": getattr(i, "hsn_code", "") or "", "purchase_price": float(i.purchase_price or 0), "gst_rate": float(i.gst_rate or 0), "stock_qty": float(i.stock_qty or 0)}
            for i in ERPItem.objects.filter(owner=user).order_by("name")[:300]
        ]
        try:
            Catalogue = apps.get_model("core_catalogs", "Catalogue")
            cat_qs = Catalogue.objects.all()
            if hasattr(Catalogue, "owner"):
                cat_qs = cat_qs.filter(owner=user)
            elif hasattr(Catalogue, "seller"):
                cat_qs = cat_qs.filter(seller=user)
            elif hasattr(Catalogue, "created_by"):
                cat_qs = cat_qs.filter(created_by=user)
            for c in cat_qs.order_by("id")[:200]:
                cname = getattr(c, "name", "") or getattr(c, "title", "") or f"Catalogue #{c.id}"
                cprice = getattr(c, "cost_price", None) or getattr(c, "base_price", None) or getattr(c, "price", None) or 0
                chsn = getattr(c, "hsn_code", "") or getattr(c, "hsn_sac", "") or ""
                cgst = getattr(c, "gst_rate", None) or getattr(c, "tax_rate", None) or 0
                cstock = getattr(c, "stock_qty", None) or getattr(c, "available_stock", None) or 0
                csku = getattr(c, "sku", "") or getattr(c, "catalog_code", "") or ""
                items.append({
                    "id": f"cat_{c.id}",
                    "source": "CATALOG",
                    "name": f"[Catalog] {cname}",
                    "raw_name": cname,
                    "sku": csku,
                    "hsn_code": str(chsn),
                    "purchase_price": float(cprice or 0),
                    "gst_rate": float(cgst or 0),
                    "stock_qty": float(cstock or 0),
                })
        except Exception:
            pass
        vendors = [
            {"id": p.id, "name": p.name}
            for p in ERPParty.objects.filter(owner=user, party_role__in=["VENDOR", "BOTH"]).order_by("name")[:200]
        ]
        return JsonResponse({
            "ok": True,
            "docs": docs,
            "online_orders": online_orders,
            "items": items,
            "vendors": vendors,
        })

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    action = payload.get("action", "create")

    with transaction.atomic():
        if action == "convert_po_to_bill":
            po = ERPPurchaseDocument.objects.filter(owner=user, pk=int(payload.get("id"))).first()
            if not po:
                return JsonResponse({"ok": False, "error": "PO not found"}, status=404)
            fnames = {f.name for f in ERPPurchaseDocument._meta.fields}
            last = ERPPurchaseDocument.objects.filter(owner=user).order_by("-id").first()
            seq = (last.id + 1) if last else 1
            bill_no = f"BILL-U{user.id}-{seq:04d}"
            while ERPPurchaseDocument.objects.filter(owner=user, doc_number=bill_no).exists():
                seq += 1
                bill_no = f"BILL-U{user.id}-{seq:04d}"
            kw = {
                "owner": user,
                "doc_type": "BILL",
                "doc_number": bill_no,
                "party_name": getattr(po, "party_name", "Vendor"),
            }
            for fn in ("party", "place_of_supply", "subtotal", "tax_total", "gst_total", "grand_total", "balance", "balance_due", "items_json", "line_items", "items"):
                if fn in fnames and hasattr(po, fn):
                    kw[fn] = getattr(po, fn)
            if "doc_date" in fnames:
                kw["doc_date"] = date.today()
            if "status" in fnames:
                kw["status"] = "OPEN"
            bill = ERPPurchaseDocument.objects.create(**kw)
            po.status = "CONVERTED"
            po.save(update_fields=["status"])
            return JsonResponse({"ok": True, "id": bill.id, "doc_number": bill.doc_number})

        if action == "delete":
            ERPPurchaseDocument.objects.filter(owner=user, pk=int(payload.get("id"))).delete()
            return JsonResponse({"ok": True})

        # Create Standard PO / Vendor Bill / Debit Note (multi-line + full GST/TDS/Dates/Notes)
        doc_type = (payload.get("doc_type") or "PO").upper()
        raw_items = payload.get("items") or []
        if not isinstance(raw_items, list) or not raw_items:
            raw_items = [{
                "item_id": payload.get("item_id") or None,
                "name": payload.get("item_name") or "Item",
                "hsn": payload.get("hsn") or "",
                "qty": payload.get("qty") or "1",
                "rate": payload.get("rate") or "0",
                "gst_rate": payload.get("gst_rate") or "18",
            }]

        place_of_supply = (payload.get("place_of_supply") or "Tamil Nadu").strip()
        is_intra = ("tamil" in place_of_supply.lower()) or place_of_supply.startswith("33")
        line_data = []
        subtotal = Decimal("0.00")
        tax_total = Decimal("0.00")

        for row in raw_items:
            item_id = row.get("item_id") or None
            item_name = (row.get("name") or row.get("item_name") or "").strip() or "Item"
            hsn = (row.get("hsn") or "").strip()
            qty = _dec(row.get("qty"), "1")
            rate = _dec(row.get("rate"), "0")
            gst_rate = _dec(row.get("gst_rate"), "18")
            line_sub = (qty * rate).quantize(Decimal("0.01"))
            line_tax = (line_sub * gst_rate / Decimal("100")).quantize(Decimal("0.01"))
            subtotal += line_sub
            tax_total += line_tax

            if item_id and doc_type == "BILL":
                it = ERPItem.objects.filter(owner=user, pk=int(item_id), is_service=False).first()
                if it:
                    item_name = it.name
                    it.stock_qty = (it.stock_qty or Decimal("0.000")) + qty
                    it.save(update_fields=["stock_qty"])

            line_data.append({
                "item_id": int(item_id) if item_id else None,
                "name": item_name,
                "hsn": hsn,
                "qty": float(qty),
                "rate": float(rate),
                "gst_rate": float(gst_rate),
                "taxable": float(line_sub),
                "tax": float(line_tax),
                "line_total": float(line_sub + line_tax),
            })

        cgst_total = (tax_total / Decimal("2")).quantize(Decimal("0.01")) if is_intra else Decimal("0.00")
        sgst_total = (tax_total - cgst_total).quantize(Decimal("0.01")) if is_intra else Decimal("0.00")
        igst_total = Decimal("0.00") if is_intra else tax_total.quantize(Decimal("0.01"))
        tds_amount = _dec(payload.get("tds_amount"), "0").quantize(Decimal("0.01"))
        grand = (subtotal + tax_total - tds_amount).quantize(Decimal("0.01"))
        amount_paid = _dec(payload.get("amount_paid"), "0").quantize(Decimal("0.01"))

        fnames = {f.name for f in ERPPurchaseDocument._meta.fields}
        prefix = "PO" if doc_type == "PO" else ("DN" if doc_type == "DEBIT_NOTE" else "BILL")
        last = ERPPurchaseDocument.objects.filter(owner=user).order_by("-id").first()
        seq = (last.id + 1) if last else 1
        doc_no = (payload.get("doc_number") or "").strip() or f"{prefix}-U{user.id}-{seq:04d}"
        while ERPPurchaseDocument.objects.filter(owner=user, doc_number=doc_no).exists():
            seq += 1
            doc_no = f"{prefix}-U{user.id}-{seq:04d}"

        doc_date_val = date.today()
        if payload.get("doc_date"):
            try:
                doc_date_val = date.fromisoformat(str(payload.get("doc_date"))[:10])
            except Exception:
                pass
        due_date_val = None
        if payload.get("due_date"):
            try:
                due_date_val = date.fromisoformat(str(payload.get("due_date"))[:10])
            except Exception:
                pass

        kw = {
            "owner": user,
            "doc_type": doc_type,
            "doc_number": doc_no,
            "party_name": (payload.get("party_name") or "").strip() or "Vendor",
        }
        if "party_gstin" in fnames:
            kw["party_gstin"] = (payload.get("party_gstin") or "").strip().upper()
        if "place_of_supply" in fnames:
            kw["place_of_supply"] = place_of_supply
        if "doc_date" in fnames:
            kw["doc_date"] = doc_date_val
        if "due_date" in fnames and due_date_val:
            kw["due_date"] = due_date_val
        if "status" in fnames:
            kw["status"] = "PAID" if (grand > 0 and amount_paid >= grand) else "OPEN"
        if "subtotal" in fnames:
            kw["subtotal"] = subtotal
        if "cgst_total" in fnames:
            kw["cgst_total"] = cgst_total
        if "sgst_total" in fnames:
            kw["sgst_total"] = sgst_total
        if "igst_total" in fnames:
            kw["igst_total"] = igst_total
        if "tax_total" in fnames:
            kw["tax_total"] = tax_total
        if "gst_total" in fnames:
            kw["gst_total"] = tax_total
        if "tds_amount" in fnames:
            kw["tds_amount"] = tds_amount
        if "grand_total" in fnames:
            kw["grand_total"] = grand
        if "amount_paid" in fnames:
            kw["amount_paid"] = amount_paid
        if "itc_eligible" in fnames:
            kw["itc_eligible"] = str(payload.get("itc_eligible", "true")).lower() not in ("false", "0", "no", "")
        if "notes" in fnames:
            kw["notes"] = (payload.get("notes") or "").strip()
        if "balance" in fnames:
            kw["balance"] = max(Decimal("0.00"), grand - amount_paid)
        if "balance_due" in fnames:
            kw["balance_due"] = max(Decimal("0.00"), grand - amount_paid)
        if "items_json" in fnames:
            kw["items_json"] = line_data
        elif "line_items" in fnames:
            kw["line_items"] = line_data
        elif "items" in fnames:
            kw["items"] = line_data

        doc = ERPPurchaseDocument.objects.create(**kw)
        return JsonResponse({"ok": True, "id": doc.id, "doc_number": doc.doc_number, "grand_total": float(grand)})


@login_required
def purchase_form_view(request, pk=None):
    import json
    from decimal import Decimal
    from django.contrib import messages
    from django.shortcuts import get_object_or_404, redirect
    if not can_access_purchases(request.user):
        messages.error(request, "Purchase access required.")
        return redirect("/api/v1/purchases/portal/")
    user = request.user
    ERPPurchaseDocument = apps.get_model("taxes", "ERPPurchaseDocument")
    ERPItem = apps.get_model("taxes", "ERPItem")
    ERPParty = apps.get_model("taxes", "ERPParty")
    doc = get_object_or_404(ERPPurchaseDocument, owner=user, pk=pk) if pk else None

    if request.method == "POST":
        action_mode = (request.POST.get("action_mode") or "ISSUE").upper()
        doc_type = (request.POST.get("doc_type") or "PO").upper()
        if doc_type not in ("PO", "BILL", "DEBIT_NOTE"):
            doc_type = "PO"
        party_name = (request.POST.get("party_name") or "").strip()
        if not party_name:
            messages.error(request, "Party / Vendor name is required.")
            return redirect(request.path)

        party_gstin = (request.POST.get("party_gstin") or "").strip().upper()[:20]
        place_of_supply = (request.POST.get("place_of_supply") or "Tamil Nadu").strip()[:60]
        doc_date = request.POST.get("doc_date") or None
        due_date = request.POST.get("due_date") or None
        itc_eligible = bool(request.POST.get("itc_eligible"))
        tds_amount = Decimal(str(request.POST.get("tds_amount") or 0))
        amount_paid = Decimal(str(request.POST.get("amount_paid") or 0))

        # Structured terms serialized cleanly into notes (0 migrations)
        pay_terms = (request.POST.get("payment_terms") or "").strip()
        del_terms = (request.POST.get("delivery_terms") or "").strip()
        raw_notes = (request.POST.get("notes_raw") or "").strip()
        note_parts = []
        if pay_terms:
            note_parts.append(f"Payment Terms: {pay_terms}")
        if del_terms:
            note_parts.append(f"Delivery Terms: {del_terms}")
        if raw_notes:
            note_parts.append(f"Notes: {raw_notes}")
        notes = " | ".join(note_parts)

        # Parse multi-line items JSON
        try:
            raw_items = json.loads(request.POST.get("items_json_payload") or "[]")
        except Exception:
            raw_items = []
        pos_low = place_of_supply.lower()
        is_intra = (pos_low == "33" or "tamil" in pos_low or (party_gstin.startswith("33") if party_gstin else False))
        if party_gstin and len(party_gstin) >= 2 and not party_gstin.startswith("33") and "tamil" not in pos_low:
            is_intra = False

        subtotal = Decimal("0")
        cgst_total = Decimal("0")
        sgst_total = Decimal("0")
        igst_total = Decimal("0")
        clean_items = []
        for it in raw_items:
            iname = (it.get("name") or "").strip()
            if not iname:
                continue
            qty = Decimal(str(it.get("qty") or 1))
            rate = Decimal(str(it.get("rate") or 0))
            gst_rate = Decimal(str(it.get("gst_rate") or 0))
            taxable = (qty * rate).quantize(Decimal("0.01"))
            tax_amt = (taxable * gst_rate / Decimal("100")).quantize(Decimal("0.01"))
            subtotal += taxable
            if is_intra:
                half = (tax_amt / Decimal("2")).quantize(Decimal("0.01"))
                cgst_total += half
                sgst_total += (tax_amt - half)
            else:
                igst_total += tax_amt
            clean_items.append({
                "item_id": str(it.get("item_id") or ""),
                "name": iname,
                "hsn": str(it.get("hsn") or ""),
                "qty": float(qty),
                "rate": float(rate),
                "gst_rate": float(gst_rate),
                "amount": float(taxable + tax_amt),
            })

        grand_total = (subtotal + cgst_total + sgst_total + igst_total - tds_amount).quantize(Decimal("0.01"))
        status_val = "DRAFT" if action_mode == "DRAFT" else "OPEN"
        if status_val == "OPEN" and amount_paid >= grand_total and grand_total > 0:
            status_val = "PAID"
        elif status_val == "OPEN" and amount_paid > 0:
            status_val = "PARTIAL"

        linked_party = ERPParty.objects.filter(owner=user, name__iexact=party_name).first()
        doc_no = (request.POST.get("doc_number") or "").strip()
        if not doc_no:
            if doc:
                doc_no = doc.doc_number
            else:
                cnt = ERPPurchaseDocument.objects.filter(owner=user).count() + 1
                doc_no = f"{doc_type}-U{user.id}-{cnt:04d}"

        fields = dict(
            doc_type=doc_type,
            doc_number=doc_no[:40],
            party=linked_party,
            party_name=party_name[:160],
            party_gstin=party_gstin,
            place_of_supply=place_of_supply[:60],
            items_json=clean_items,
            subtotal=subtotal,
            cgst_total=cgst_total,
            sgst_total=sgst_total,
            igst_total=igst_total,
            tds_amount=tds_amount,
            grand_total=grand_total,
            amount_paid=amount_paid,
            itc_eligible=itc_eligible,
            status=status_val,
            notes=notes,
        )
        if doc_date:
            fields["doc_date"] = doc_date
        if due_date:
            fields["due_date"] = due_date

        if doc:
            for k, v in fields.items():
                setattr(doc, k, v)
            doc.save()
            messages.success(request, f"{doc.doc_number} updated ({status_val}).")
        else:
            doc = ERPPurchaseDocument.objects.create(owner=user, **fields)
            messages.success(request, f"{doc.doc_number} saved ({status_val}).")

        # Increment ERPItem stock only when BILL is ISSUED (not draft)
        if doc_type == "BILL" and status_val != "DRAFT" and not pk:
            for it in clean_items:
                iid = it.get("item_id") or ""
                if iid.isdigit():
                    ERPItem.objects.filter(owner=user, pk=int(iid)).update(
                        stock_qty=apps.get_model("taxes", "ERPItem").objects.get(pk=int(iid)).stock_qty + Decimal(str(it["qty"]))
                    )
        return redirect("/api/v1/purchases/portal/")

    # Build Parties + Items JSON for client pickers
    parties_data = [
        {
            "id": p.id,
            "name": p.name,
            "party_role": p.party_role,
            "gstin": p.gstin or "",
            "place_of_supply": p.place_of_supply or "33",
            "payment_terms_days": p.payment_terms_days or 30,
        }
        for p in ERPParty.objects.filter(owner=user).order_by("name")[:300]
    ]
    items_data = [
        {
            "id": str(i.id),
            "source": "ERP",
            "name": f"[ERP] {i.name}",
            "raw_name": i.name,
            "hsn": getattr(i, "hsn_code", "") or "",
            "rate": float(i.purchase_price or 0),
            "gst_rate": float(i.gst_rate or 0),
            "stock_qty": float(i.stock_qty or 0),
        }
        for i in ERPItem.objects.filter(owner=user).order_by("name")[:300]
    ]
    try:
        Catalogue = apps.get_model("core_catalogs", "Catalogue")
        cat_qs = Catalogue.objects.all()
        if hasattr(Catalogue, "owner"):
            cat_qs = cat_qs.filter(owner=user)
        elif hasattr(Catalogue, "seller"):
            cat_qs = cat_qs.filter(seller=user)
        elif hasattr(Catalogue, "created_by"):
            cat_qs = cat_qs.filter(created_by=user)
        for c in cat_qs.order_by("id")[:200]:
            cname = getattr(c, "name", "") or getattr(c, "title", "") or f"Catalogue #{c.id}"
            cprice = getattr(c, "cost_price", None) or getattr(c, "base_price", None) or getattr(c, "price", None) or 0
            chsn = getattr(c, "hsn_code", "") or getattr(c, "hsn_sac", "") or ""
            cgst = getattr(c, "gst_rate", None) or getattr(c, "tax_rate", None) or 0
            items_data.append({
                "id": f"cat_{c.id}",
                "source": "CATALOG",
                "name": f"[Catalog] {cname}",
                "raw_name": cname,
                "hsn": str(chsn),
                "rate": float(cprice or 0),
                "gst_rate": float(cgst or 0),
                "stock_qty": 0,
            })
    except Exception:
        pass

    return render(
        request,
        "purchases/purchase_form.html",
        {
            "doc": doc,
            "parties_json": json.dumps(parties_data),
            "items_json_catalog": json.dumps(items_data),
            "existing_items_json": json.dumps(doc.items_json if doc and doc.items_json else []),
            "page_title": f"Edit {doc.doc_number}" if doc else "New Purchase Document",
            "active_nav": "purchases",
        },
    )
