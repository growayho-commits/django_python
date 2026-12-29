import json
from datetime import date, timedelta
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from apps.finances.taxes.models.erp_models import ERPDeliveryChallan, ERPItem, ERPParty, ERPSalesDocument


def _dec(val, default="0.00"):
    try:
        return Decimal(default) if val in (None, "") else Decimal(str(val))
    except Exception:
        return Decimal(default)


def _next_doc_no(user, doc_type):
    pm = {"QUOTE": "QTN", "SALES_ORDER": "SO", "INVOICE": "INV", "BILL_OF_SUPPLY": "BOS", "RETAINER": "RET", "CREDIT_NOTE": "CN"}
    prefix = pm.get(doc_type, "INV")
    last = ERPSalesDocument.objects.filter(owner=user).order_by("-id").first()
    seq = (last.id + 1) if last else 1
    cand = f"{prefix}-U{user.id}-{seq:04d}"
    while ERPSalesDocument.objects.filter(owner=user, doc_number=cand).exists():
        seq += 1
        cand = f"{prefix}-U{user.id}-{seq:04d}"
    return cand


@login_required
def sales_workspace_view(request):
    req_type = (request.GET.get("type") or "").strip().upper()
    valid_list_types = {"DC", "QUOTE", "SALES_ORDER", "INVOICE", "CREDIT_NOTE"}
    list_type = req_type if req_type in valid_list_types else ""

    all_docs = list(ERPSalesDocument.objects.filter(owner=request.user).order_by("-doc_date", "-id")[:300])
    challans = list(ERPDeliveryChallan.objects.filter(owner=request.user).order_by("-dc_date", "-id")[:200])

    counts = {"all": len(all_docs), "quote": 0, "so": 0, "invoice": 0, "credit_note": 0, "dc": len(challans)}
    for d in all_docs:
        if d.doc_type == "QUOTE":
            counts["quote"] += 1
        elif d.doc_type == "SALES_ORDER":
            counts["so"] += 1
        elif d.doc_type in ("INVOICE", "BILL_OF_SUPPLY", "RETAINER"):
            counts["invoice"] += 1
        elif d.doc_type == "CREDIT_NOTE":
            counts["credit_note"] += 1

    dc_counts = {
        "all": len(challans),
        "open": sum(1 for c in challans if (c.status or "").upper() in ("OPEN", "DRAFT", "DISPATCHED")),
        "partial": sum(1 for c in challans if (c.status or "").upper() == "PARTIAL"),
        "returned": sum(1 for c in challans if (c.status or "").upper() == "RETURNED"),
    }

    if list_type == "QUOTE":
        docs = [d for d in all_docs if d.doc_type == "QUOTE"]
    elif list_type == "SALES_ORDER":
        docs = [d for d in all_docs if d.doc_type == "SALES_ORDER"]
    elif list_type == "INVOICE":
        docs = [d for d in all_docs if d.doc_type in ("INVOICE", "BILL_OF_SUPPLY", "RETAINER")]
    elif list_type == "CREDIT_NOTE":
        docs = [d for d in all_docs if d.doc_type == "CREDIT_NOTE"]
    elif list_type == "DC":
        docs = []
    else:
        docs = all_docs

    doc_counts = {
        "all": len(docs),
        "draft": sum(1 for d in docs if (d.status or "").upper() == "DRAFT"),
        "issued": sum(1 for d in docs if (d.status or "").upper() in ("ISSUED", "APPROVED", "SENT", "OPEN")),
        "paid": sum(1 for d in docs if (d.status or "").upper() == "PAID"),
    }

    meta = {
        "DC": ("Delivery Challans (DC)", "Search DC No, Party, Type or use + to create...", "New Delivery Challan (DC)"),
        "QUOTE": ("Quotes / Estimates", "Search Quote No, Customer or use + to create...", "New Quote / Estimate"),
        "SALES_ORDER": ("Sales Orders", "Search SO No, Customer or use + to create...", "New Sales Order"),
        "INVOICE": ("Tax Invoices / Sales Bills", "Search Invoice No, Customer or use + to create...", "New Tax Invoice"),
        "CREDIT_NOTE": ("Credit Notes", "Search Credit Note No, Customer or use + to create...", "New Credit Note"),
    }
    if list_type in meta:
        page_title, search_placeholder, add_label = meta[list_type]
        add_href = f"/api/v1/finances/portal/sales/new/?type={list_type}"
    else:
        page_title = "Sales (Billing / Stock Out)"
        search_placeholder = "Search Invoice, Quote, SO, Customer or use + to create... (Press /)"
        add_label = "New Sales Document"
        add_href = "/api/v1/finances/portal/sales/new/"

    return render(request, "finances/sales_workspace.html", {
        "page_title": page_title,
        "list_type": list_type,
        "search_placeholder": search_placeholder,
        "add_label": add_label,
        "add_href": add_href,
        "active_nav": "sales",
        "docs": docs,
        "counts": counts,
        "dc_counts": dc_counts,
        "doc_counts": doc_counts,
        "challans": challans,
        "insights": (__import__("apps.finances.services.overview_insights_service", fromlist=["get_hybrid_overview_insights"]).get_hybrid_overview_insights(request.user) if not list_type else None),
    })


@login_required
def sales_form_view(request, pk=None):
    doc = get_object_or_404(ERPSalesDocument, owner=request.user, pk=pk) if pk else None
    if request.method == "POST":
        doc_type = (request.POST.get("doc_type") or "INVOICE").strip().upper()
        if doc_type != "DC" and doc_type not in dict(ERPSalesDocument.DOC_TYPES):
            doc_type = "INVOICE"
        doc_number = (request.POST.get("doc_number") or "").strip() or (doc.doc_number if doc else _next_doc_no(request.user, doc_type))
        party_name = (request.POST.get("party_name") or "").strip() or "Walk-in Customer"
        party_gstin = (request.POST.get("party_gstin") or "").strip().upper()[:20]
        pos_state = (request.POST.get("place_of_supply") or "33").strip()[:4] or "33"
        submit_mode = (request.POST.get("submit_mode") or "issue").strip().lower()
        status = "DRAFT" if submit_mode == "draft" else ("PAID" if (doc and doc.status == "PAID") else "ISSUED")

        names = request.POST.getlist("item_name[]")
        hsns = request.POST.getlist("item_hsn[]")
        qtys = request.POST.getlist("item_qty[]")
        rates = request.POST.getlist("item_rate[]")
        gsts = request.POST.getlist("item_gst[]")
        items_list, subtotal, tax_total = [], Decimal("0.00"), Decimal("0.00")
        for i, nm in enumerate(names):
            nm = (nm or "").strip()
            if not nm:
                continue
            q = _dec(qtys[i] if i < len(qtys) else "1", "1")
            r = _dec(rates[i] if i < len(rates) else "0", "0")
            g = _dec(gsts[i] if i < len(gsts) else "0", "0")
            ls = (q * r).quantize(Decimal("0.01"))
            lt = (ls * g / Decimal("100")).quantize(Decimal("0.01"))
            subtotal += ls
            tax_total += lt
            items_list.append({"name": nm, "hsn": (hsns[i] if i < len(hsns) else "").strip(), "qty": float(q), "rate": float(r), "gst": float(g), "amount": float(ls + lt)})

        is_igst = pos_state != "33"
        cgst = Decimal("0.00") if is_igst else (tax_total / Decimal("2")).quantize(Decimal("0.01"))
        sgst = Decimal("0.00") if is_igst else (tax_total - cgst)
        igst = tax_total if is_igst else Decimal("0.00")
        tcs = _dec(request.POST.get("tds_tcs_amount"), "0")
        grand = (subtotal + tax_total + tcs).quantize(Decimal("0.01"))
        paid = _dec(request.POST.get("amount_paid"), "0")
        if paid >= grand and grand > 0 and status != "DRAFT":
            status = "PAID"

        if doc_type == "DC" and not doc:
            seq = ERPDeliveryChallan.objects.filter(owner=request.user).count() + 1
            dc_no = (request.POST.get("doc_number") or "").strip() or f"DC-U{request.user.id}-{seq:04d}"
            try:
                dc_dt = date.fromisoformat((request.POST.get("doc_date") or "").strip())
            except Exception:
                dc_dt = date.today()
            dc_dir = (request.POST.get("dc_direction") or "OUTWARD").strip().upper()
            if dc_dir not in dict(ERPDeliveryChallan.DIRECTIONS):
                dc_dir = "OUTWARD"
            dc_purpose = (request.POST.get("dc_type") or "SAMPLE_TEST_RETURNABLE").strip().upper()
            if dc_purpose not in dict(ERPDeliveryChallan.TYPES):
                dc_purpose = "SAMPLE_TEST_RETURNABLE"
            src_doc_id = (request.POST.get("source_doc_id") or "").strip()
            src_doc = ERPSalesDocument.objects.filter(owner=request.user, pk=src_doc_id).first() if src_doc_id.isdigit() else None
            dc = ERPDeliveryChallan.objects.create(
                owner=request.user,
                dc_direction=dc_dir,
                dc_type=dc_purpose,
                dc_number=dc_no,
                party=ERPParty.objects.filter(owner=request.user, name__iexact=party_name).first() or (src_doc.party if src_doc else None),
                party_name=party_name,
                dc_date=dc_dt,
                items_json=items_list,
                total_value=grand,
                vehicle_no=(request.POST.get("vehicle_no") or "").strip()[:40],
                transporter=(request.POST.get("transporter") or "").strip()[:120],
                eway_bill_no=(request.POST.get("eway_bill_no") or "").strip()[:40],
                converted_invoice=src_doc if (src_doc and src_doc.doc_type in ("INVOICE", "BILL_OF_SUPPLY")) else None,
                status="DRAFT" if submit_mode == "draft" else "OPEN",
                notes=(request.POST.get("notes") or "").strip(),
            )
            messages.success(request, f"Delivery Challan {dc.dc_number} saved ({dc.get_dc_type_display()}).")
            return redirect("/api/v1/finances/portal/sales/?type=DC")

        if not doc:
            doc = ERPSalesDocument(owner=request.user)
        doc.doc_type, doc.doc_number = doc_type, doc_number
        doc.party = ERPParty.objects.filter(owner=request.user, name__iexact=party_name).first()
        doc.party_name, doc.party_gstin, doc.place_of_supply = party_name, party_gstin, pos_state
        try:
            doc.doc_date = date.fromisoformat((request.POST.get("doc_date") or "").strip())
        except Exception:
            doc.doc_date = date.today()
        try:
            doc.due_date = date.fromisoformat((request.POST.get("due_date") or "").strip())
        except Exception:
            doc.due_date = doc.doc_date + timedelta(days=30)
        doc.items_json, doc.subtotal = items_list, subtotal
        doc.cgst_total, doc.sgst_total, doc.igst_total = cgst, sgst, igst
        doc.tds_tcs_amount, doc.grand_total, doc.amount_paid = tcs, grand, paid
        doc.status, doc.notes = status, (request.POST.get("notes") or "").strip()
        doc.save()
        _sc_cnt, _tp_notes = _auto_create_service_calls_from_invoice(request.user, doc)
        _extra = ""
        if _sc_cnt:
            _extra += f" | Auto-added {_sc_cnt} installation call(s) to Call Register."
        if _tp_notes:
            _extra += " | Third-party service: " + "; ".join(_tp_notes)
        messages.success(request, f"{doc.get_doc_type_display()} {doc.doc_number} saved ({doc.status}).{_extra}")
        return redirect("finances:sales_workspace")

    parties = ERPParty.objects.filter(owner=request.user).order_by("name")[:300]
    picker_items = [{"name": i.name, "hsn": getattr(i, "hsn_code", "") or "", "rate": float(getattr(i, "sale_price", 0) or 0), "gst": float(getattr(i, "gst_rate", 18) or 18), "src": "ERP"} for i in ERPItem.objects.filter(owner=request.user).order_by("name")[:300] if i.name]
    # BATCH3_MIXED_SAC_PICKER: allow Product (HSN) + Installation/Service (SAC) lines on ONE invoice
    try:
        from apps.catalogs.core_catalogs.models import CoreCatalogProfile as _CC_SAC
        for _cp in _CC_SAC.objects.filter(owner=request.user, requires_installation_service=True).exclude(service_sac_code="")[:150]:
            picker_items.append({
                "name": f"Installation - {_cp.name}",
                "hsn": (_cp.service_sac_code or "998719").strip(),
                "rate": 0.0,
                "gst": 18.0,
                "src": "SERVICE_SAC",
            })
    except Exception:
        pass
    try:
        from apps.professional_network.models import ProfessionalProfile as _PP_SAC
        for _sp in _PP_SAC.objects.filter(user=request.user).order_by("skill_title")[:150]:
            if _sp.skill_title:
                picker_items.append({
                    "name": f"Service - {_sp.skill_title}",
                    "hsn": (getattr(_sp, "hsn_service_code", "") or "998719").strip(),
                    "rate": float(getattr(_sp, "starting_fee", 0) or 0),
                    "gst": float(getattr(_sp, "gst_percentage", 18) or 18),
                    "src": "SERVICE_SAC",
                })
    except Exception:
        pass
    try:
        from apps.catalogs.core_catalogs.models import CoreCatalogProfile
        cqs = CoreCatalogProfile.objects.all() if (request.user.is_superuser or request.user.is_staff) else CoreCatalogProfile.objects.filter(owner=request.user)
        for c in cqs.order_by("name")[:300]:
            picker_items.append({"name": c.name, "hsn": getattr(c, "hsn_sac_code", "") or getattr(c, "hsn_code", "") or "", "rate": float(c.base_price or 0), "gst": float(getattr(c, "gst_percentage", 5) or 5), "src": "Catalog"})
    except Exception:
        pass
    req_type = (request.GET.get("type") or "").strip().upper()
    valid_types = {"DC", "QUOTE", "SALES_ORDER", "INVOICE", "BILL_OF_SUPPLY", "RETAINER", "CREDIT_NOTE"}
    locked_type = req_type if (not doc and req_type in valid_types) else ""
    title_map = {
        "DC": "New Delivery Challan (DC)",
        "QUOTE": "New Quote / Estimate",
        "SALES_ORDER": "New Sales Order",
        "INVOICE": "New Tax Invoice / Sales Bill",
        "BILL_OF_SUPPLY": "New Bill of Supply",
        "RETAINER": "New Retainer Invoice",
        "CREDIT_NOTE": "New Credit Note",
    }
    sub_map = {
        "DC": "Sample, trial, demo, or dispatch challan — prices are hidden on Print DC.",
        "QUOTE": "Price quotation for buyer approval. Convert to DC, SO, or Invoice from the Sales Hub ⋮ menu.",
        "SALES_ORDER": "Confirmed buyer order prior to dispatch DC or Tax Invoice.",
        "INVOICE": "GST/IGST auto-switch tax invoice with payment tracking.",
        "CREDIT_NOTE": "Sales return or price adjustment against an issued invoice.",
    }
    eff_type = locked_type or (doc.doc_type if doc else "INVOICE")
    form_title = title_map.get(eff_type, "New Sales Document") if not doc else f"Edit {doc.doc_number}"
    form_sub = sub_map.get(eff_type, "")
    return render(request, "finances/sales_form.html", {
        "page_title": "Edit Sales Document" if doc else "New Sales Document",
        "active_nav": "sales",
        "doc": doc,
        "doc_types": [("DC", "Delivery Challan (DC)")] + list(ERPSalesDocument.DOC_TYPES),
        "initial_type": eff_type,
        "locked_type": locked_type,
        "dc_directions": ERPDeliveryChallan.DIRECTIONS,
        "dc_types": ERPDeliveryChallan.TYPES,
        "source_docs": list(ERPSalesDocument.objects.filter(owner=request.user, doc_type__in=("QUOTE", "SALES_ORDER", "INVOICE", "BILL_OF_SUPPLY")).order_by("-doc_date", "-id")[:100]),
        "source_docs_json": json.dumps([
            {
                "id": sd.id,
                "label": f"{sd.doc_type} · {sd.doc_number} · {sd.party_name}",
                "party_name": sd.party_name,
                "party_gstin": sd.party_gstin,
                "pos": sd.place_of_supply,
                "notes": sd.notes,
                "items": sd.items_json or [],
            }
            for sd in ERPSalesDocument.objects.filter(owner=request.user, doc_type__in=("QUOTE", "SALES_ORDER", "INVOICE", "BILL_OF_SUPPLY")).order_by("-doc_date", "-id")[:100]
        ]),
        "form_title": form_title,
        "form_sub": form_sub,
        "parties": parties,
        "parties_json": json.dumps([{"name": p.name, "gstin": getattr(p, "gstin", "") or "", "pos": getattr(p, "place_of_supply", "33") or "33"} for p in parties]),
        "picker_items": picker_items,
        "picker_items_json": json.dumps(picker_items),
        "default_items": (doc.items_json if (doc and doc.items_json) else [{"name": "", "hsn": "", "qty": 1, "rate": 0, "gst": 18}]),
        "today_str": (doc.doc_date.isoformat() if doc else date.today().isoformat()),
        "due_str": (doc.due_date.isoformat() if (doc and doc.due_date) else (date.today() + timedelta(days=30)).isoformat()),
    })


@login_required
def sales_status_action_view(request, pk):
    if request.method != "POST":
        return redirect("finances:sales_workspace")
    doc = get_object_or_404(ERPSalesDocument, owner=request.user, pk=pk)
    act = (request.POST.get("act") or "").strip().lower()
    if act == "mark_paid":
        doc.amount_paid, doc.status = doc.grand_total, "PAID"
        doc.save(update_fields=["amount_paid", "status"])
        messages.success(request, f"{doc.doc_number} marked PAID.")
    elif act == "void":
        doc.status = "VOID"
        doc.save(update_fields=["status"])
        messages.warning(request, f"{doc.doc_number} voided.")
    elif act == "convert_invoice" and doc.doc_type in ("QUOTE", "SALES_ORDER"):
        inv = ERPSalesDocument.objects.create(
            owner=request.user, doc_type="INVOICE", doc_number=_next_doc_no(request.user, "INVOICE"),
            party=doc.party, party_name=doc.party_name, party_gstin=doc.party_gstin, place_of_supply=doc.place_of_supply,
            source_doc=doc, doc_date=date.today(), due_date=date.today() + timedelta(days=30),
            items_json=doc.items_json, subtotal=doc.subtotal, cgst_total=doc.cgst_total, sgst_total=doc.sgst_total,
            igst_total=doc.igst_total, tds_tcs_amount=doc.tds_tcs_amount, grand_total=doc.grand_total, status="ISSUED", notes=doc.notes,
        )
        doc.status = "CONVERTED"
        doc.save(update_fields=["status"])
        _auto_create_service_calls_from_invoice(request.user, inv)
        messages.success(request, f"Converted to Invoice {inv.doc_number}.")
    elif act == "create_dc":
        seq = ERPDeliveryChallan.objects.filter(owner=request.user).count() + 1
        dc_type = "SUPPLY" if doc.doc_type == "INVOICE" else "APPROVAL"
        dc = ERPDeliveryChallan.objects.create(
            owner=request.user,
            dc_direction="OUTWARD",
            dc_type=dc_type,
            dc_number=f"DC-U{request.user.id}-{seq:04d}",
            party=doc.party,
            party_name=doc.party_name,
            dc_date=date.today(),
            items_json=doc.items_json or [],
            total_value=doc.grand_total,
            status="OPEN",
            notes=f"Created from {doc.doc_type} {doc.doc_number}",
        )
        messages.success(request, f"Delivery Challan {dc.dc_number} created.")
        return redirect("finances:erp_challan_print", pk=dc.pk)
    return redirect("finances:sales_workspace")


def _compute_doc_totals(items_list, pos_code="33", home_code="33"):
    sub = Decimal("0.00")
    tax = Decimal("0.00")
    clean = []
    for ln in (items_list or []):
        qty = _dec(ln.get("qty"), "1")
        rate = _dec(ln.get("rate"), "0")
        gst = _dec(ln.get("gst"), "18")
        amt = (qty * rate).quantize(Decimal("0.01"))
        t = (amt * gst / Decimal("100")).quantize(Decimal("0.01"))
        sub += amt
        tax += t
        clean.append({
            "name": (ln.get("name") or ln.get("item_name") or "Item").strip(),
            "hsn": (ln.get("hsn") or "").strip(),
            "qty": float(qty),
            "rate": float(rate),
            "gst": float(gst),
            "amount": float(amt),
            **({"item_id": ln["item_id"]} if ln.get("item_id") else {}),
        })
    is_inter = bool(pos_code and home_code and str(pos_code).strip() != str(home_code).strip())
    if is_inter:
        cgst = sgst = Decimal("0.00")
        igst = tax
    else:
        cgst = (tax / Decimal("2")).quantize(Decimal("0.01"))
        sgst = tax - cgst
        igst = Decimal("0.00")
    grand = sub + cgst + sgst + igst
    return clean, sub, cgst, sgst, igst, grand


@login_required
def sales_bulk_convert_view(request):
    from django.http import JsonResponse
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)
    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    source_kind = (payload.get("source_kind") or "DOC").strip().upper()
    target_type = (payload.get("target_type") or "").strip().upper()
    raw_ids = payload.get("ids") or []
    ids = [int(i) for i in raw_ids if str(i).isdigit()]
    if not ids:
        return JsonResponse({"ok": False, "error": "Select at least 1 row."}, status=400)

    if source_kind == "DC":
        dcs = list(ERPDeliveryChallan.objects.filter(owner=request.user, pk__in=ids).order_by("dc_date", "id"))
        if not dcs:
            return JsonResponse({"ok": False, "error": "No matching Delivery Challans found."}, status=404)

        if target_type == "MARK_RETURNED":
            for dc in dcs:
                if (dc.status or "").upper() != "RETURNED":
                    dc.status = "RETURNED"
                    dc.save(update_fields=["status"])
            messages.success(request, f"Marked {len(dcs)} Delivery Challan(s) as RETURNED.")
            return JsonResponse({"ok": True, "redirect_url": "/api/v1/finances/portal/sales/?type=DC"})

        if target_type not in ("QUOTE", "SALES_ORDER", "INVOICE", "CREDIT_NOTE"):
            return JsonResponse({"ok": False, "error": "Unsupported target type."}, status=400)

        primary = dcs[0]
        party_obj = primary.party
        pos = (party_obj.place_of_supply if party_obj and party_obj.place_of_supply else "33")
        merged_items = []
        src_nums = []
        for dc in dcs:
            src_nums.append(dc.dc_number)
            for ln in (dc.items_json or []):
                merged_items.append(ln)

        clean, sub, cgst, sgst, igst, grand = _compute_doc_totals(merged_items, pos_code=pos, home_code="33")
        doc = ERPSalesDocument.objects.create(
            owner=request.user,
            doc_type=target_type,
            doc_number=_next_doc_no(request.user, target_type),
            party=party_obj,
            party_name=primary.party_name,
            party_gstin=party_obj.gstin if party_obj else "",
            place_of_supply=pos,
            doc_date=date.today(),
            due_date=date.today() + timedelta(days=30),
            items_json=clean,
            subtotal=sub,
            cgst_total=cgst,
            sgst_total=sgst,
            igst_total=igst,
            grand_total=grand,
            status="DRAFT",
            notes=f"Converted from DC(s): {', '.join(src_nums)}",
        )
        if target_type == "INVOICE":
            for dc in dcs:
                dc.converted_invoice = doc
                dc.save(update_fields=["converted_invoice"])
        messages.success(request, f"Created {doc.doc_number} from {len(dcs)} DC(s). Please review and Save & Issue.")
        return JsonResponse({"ok": True, "id": doc.id, "redirect_url": f"/api/v1/finances/portal/sales/{doc.id}/edit/"})

    # source_kind == "DOC"
    docs = list(ERPSalesDocument.objects.filter(owner=request.user, pk__in=ids).order_by("doc_date", "id"))
    if not docs:
        return JsonResponse({"ok": False, "error": "No matching Sales Documents found."}, status=404)

    if target_type == "DC_EACH":
        seq = ERPDeliveryChallan.objects.filter(owner=request.user).count()
        created_nos = []
        for sd in docs:
            seq += 1
            dc_no = f"DC-U{request.user.id}-{seq:04d}"
            dc_purpose = "NON_RETURNABLE" if sd.doc_type in ("INVOICE", "BILL_OF_SUPPLY") else "APPROVAL_RETURNABLE"
            dc = ERPDeliveryChallan.objects.create(
                owner=request.user,
                dc_direction="OUTWARD",
                dc_type=dc_purpose,
                dc_number=dc_no,
                party=sd.party,
                party_name=sd.party_name,
                dc_date=date.today(),
                items_json=sd.items_json or [],
                total_value=sd.grand_total or Decimal("0.00"),
                converted_invoice=sd if sd.doc_type in ("INVOICE", "BILL_OF_SUPPLY") else None,
                status="OPEN",
                notes=f"Converted from {sd.doc_type}: {sd.doc_number}",
            )
            created_nos.append(dc.dc_number)
        messages.success(request, f"Created {len(created_nos)} Delivery Challan(s): {', '.join(created_nos)}")
        return JsonResponse({"ok": True, "redirect_url": "/api/v1/finances/portal/sales/?type=DC"})

    if target_type == "DC":
        primary = docs[0]
        seq = ERPDeliveryChallan.objects.filter(owner=request.user).count() + 1
        merged_items = []
        src_nums = []
        total_val = Decimal("0.00")
        for sd in docs:
            src_nums.append(f"{sd.doc_type} {sd.doc_number}")
            total_val += (sd.grand_total or Decimal("0.00"))
            for ln in (sd.items_json or []):
                merged_items.append(ln)
        dc_purpose = "NON_RETURNABLE" if all(sd.doc_type in ("INVOICE", "BILL_OF_SUPPLY") for sd in docs) else "APPROVAL_RETURNABLE"
        dc = ERPDeliveryChallan.objects.create(
            owner=request.user,
            dc_direction="OUTWARD",
            dc_type=dc_purpose,
            dc_number=f"DC-U{request.user.id}-{seq:04d}",
            party=primary.party,
            party_name=primary.party_name,
            dc_date=date.today(),
            items_json=merged_items,
            total_value=total_val,
            converted_invoice=primary if primary.doc_type in ("INVOICE", "BILL_OF_SUPPLY") else None,
            status="OPEN",
            notes=f"Merged from: {', '.join(src_nums)}",
        )
        messages.success(request, f"Created merged Delivery Challan {dc.dc_number} from {len(docs)} doc(s).")
        return JsonResponse({"ok": True, "id": dc.id, "redirect_url": "/api/v1/finances/portal/sales/?type=DC"})

    if target_type in ("QUOTE", "SALES_ORDER", "INVOICE", "CREDIT_NOTE"):
        primary = docs[0]
        pos = primary.place_of_supply or "33"
        merged_items = []
        src_nums = []
        for sd in docs:
            src_nums.append(f"{sd.doc_type} {sd.doc_number}")
            for ln in (sd.items_json or []):
                merged_items.append(ln)
        clean, sub, cgst, sgst, igst, grand = _compute_doc_totals(merged_items, pos_code=pos, home_code="33")
        new_doc = ERPSalesDocument.objects.create(
            owner=request.user,
            doc_type=target_type,
            doc_number=_next_doc_no(request.user, target_type),
            party=primary.party,
            party_name=primary.party_name,
            party_gstin=primary.party_gstin,
            place_of_supply=pos,
            doc_date=date.today(),
            due_date=date.today() + timedelta(days=30),
            items_json=clean,
            subtotal=sub,
            cgst_total=cgst,
            sgst_total=sgst,
            igst_total=igst,
            grand_total=grand,
            status="DRAFT",
            notes=f"Merged from: {', '.join(src_nums)}",
        )
        messages.success(request, f"Created {new_doc.doc_number} from {len(docs)} doc(s). Please review and Save & Issue.")
        return JsonResponse({"ok": True, "id": new_doc.id, "redirect_url": f"/api/v1/finances/portal/sales/{new_doc.id}/edit/"})

    return JsonResponse({"ok": False, "error": "Unsupported target type."}, status=400)


def _auto_create_service_calls_from_invoice(user, doc):
    """Auto-add Call Register rows for SELF-serviced products requiring installation when an INVOICE is issued."""
    created_count = 0
    third_party_notes = []
    if not doc or getattr(doc, "doc_type", "") != "INVOICE":
        return created_count, third_party_notes
    if (getattr(doc, "status", "") or "").upper() not in ("ISSUED", "PAID"):
        return created_count, third_party_notes
    try:
        from apps.catalogs.core_catalogs.models import CoreCatalogProfile
        from apps.professional_network.models.service_desk import ServiceCall, InstallationReport
    except Exception:
        return created_count, third_party_notes

    cat_fields = {f.name for f in CoreCatalogProfile._meta.get_fields()}
    owner_kw = {}
    for fk in ("owner", "seller", "user", "created_by"):
        if fk in cat_fields:
            owner_kw[fk] = user
            break
    name_field = "title" if "title" in cat_fields else ("name" if "name" in cat_fields else None)
    if not name_field:
        return created_count, third_party_notes

    sc_fields = {f.name for f in ServiceCall._meta.get_fields()}
    doc_no = (getattr(doc, "doc_number", "") or "").strip()
    party_name = (getattr(doc, "party_name", "") or "Customer").strip()
    party_phone = ""
    try:
        p = ERPParty.objects.filter(owner=user, name__iexact=party_name).first()
        if p:
            party_phone = (getattr(p, "phone", "") or getattr(p, "mobile", "") or "").strip()
    except Exception:
        pass

    for ln in (getattr(doc, "items_json", None) or []):
        iname = (ln.get("name") or "").strip()
        if not iname:
            continue
        q = CoreCatalogProfile.objects.filter(**owner_kw, **{f"{name_field}__iexact": iname}).first()
        if not q or not getattr(q, "requires_installation_service", False):
            continue
        handled = (getattr(q, "service_handled_by", "SELF") or "SELF").upper()
        if handled == "NONE":
            continue
        if handled == "THIRD_PARTY":
            pname = (getattr(q, "service_provider_name", "") or "Third Party").strip()
            pphone = (getattr(q, "service_provider_phone", "") or "").strip()
            third_party_notes.append(f"{iname}: {pname}" + (f" ({pphone})" if pphone else ""))
            continue
        # SELF: avoid duplicate calls for same Invoice + Product
        if ServiceCall.objects.filter(owner=user, source="INVOICE", sales_doc_no=doc_no, product_name__iexact=iname).exists():
            continue
        kwargs = {"owner": user, "source": "INVOICE"}
        if "record_kind" in sc_fields:
            kwargs["record_kind"] = "CALL"
        if "status" in sc_fields:
            kwargs["status"] = "OPEN"
        if "call_type" in sc_fields:
            kwargs["call_type"] = "INSTALLATION"
        if "customer_name" in sc_fields:
            kwargs["customer_name"] = party_name[:150]
        if "customer_phone" in sc_fields:
            kwargs["customer_phone"] = party_phone[:32]
        if "product_name" in sc_fields:
            kwargs["product_name"] = iname[:150]
        if "sales_doc_no" in sc_fields:
            kwargs["sales_doc_no"] = doc_no[:60]
        if "invoice_doc_no" in sc_fields:
            kwargs["invoice_doc_no"] = doc_no[:60]
        if "complaint" in sc_fields:
            kwargs["complaint"] = f"Installation required ({doc_no}): {iname}"[:250]
        if "call_no" in sc_fields:
            kwargs["call_no"] = f"CALL-INV-{doc.pk}-{ServiceCall.objects.filter(owner=user).count() + 1}"[:60]
        call_obj = ServiceCall.objects.create(**kwargs)
        try:
            ir_fields = {f.name for f in InstallationReport._meta.get_fields()}
            if not InstallationReport.objects.filter(owner=user, linked_call=call_obj).exists():
                ir_kwargs = {"owner": user}
                if "linked_call" in ir_fields:
                    ir_kwargs["linked_call"] = call_obj
                if "report_no" in ir_fields:
                    ir_kwargs["report_no"] = f"INST-INV-{doc.pk}-{InstallationReport.objects.filter(owner=user).count() + 1}"[:60]
                if "customer_name" in ir_fields:
                    ir_kwargs["customer_name"] = party_name[:150]
                if "customer_phone" in ir_fields:
                    ir_kwargs["customer_phone"] = party_phone[:32]
                if "product_name" in ir_fields:
                    ir_kwargs["product_name"] = iname[:160]
                if "warranty_months" in ir_fields:
                    ir_kwargs["warranty_months"] = int(getattr(q, "warranty_months", 12) or 12)
                if "status" in ir_fields:
                    ir_kwargs["status"] = "DRAFT"
                if "notes" in ir_fields:
                    ir_kwargs["notes"] = f"Auto-created from Invoice {doc_no} ({iname})"[:250]
                elif "remarks" in ir_fields:
                    ir_kwargs["remarks"] = f"Auto-created from Invoice {doc_no} ({iname})"[:250]
                InstallationReport.objects.create(**ir_kwargs)
        except Exception:
            pass
        created_count += 1
    return created_count, third_party_notes
