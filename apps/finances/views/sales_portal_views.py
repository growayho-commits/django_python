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
        messages.success(request, f"{doc.get_doc_type_display()} {doc.doc_number} saved ({doc.status}).")
        return redirect("finances:sales_workspace")

    parties = ERPParty.objects.filter(owner=request.user).order_by("name")[:300]
    picker_items = [{"name": i.name, "hsn": getattr(i, "hsn_code", "") or "", "rate": float(getattr(i, "sale_price", 0) or 0), "gst": float(getattr(i, "gst_rate", 18) or 18), "src": "ERP"} for i in ERPItem.objects.filter(owner=request.user).order_by("name")[:300] if i.name]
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
