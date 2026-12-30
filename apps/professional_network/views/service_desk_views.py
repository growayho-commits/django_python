
def _lookup_service_sac_code(user, product_name, default_sac="998719"):
    """Return ONLY CoreCatalogProfile.service_sac_code (never product HSN)."""
    pname = (product_name or "").strip()
    if not pname:
        return default_sac
    try:
        from apps.catalogs.core_catalogs.models import CoreCatalogProfile
        obj = (
            CoreCatalogProfile.objects.filter(owner=user, name__iexact=pname)
            .only("service_sac_code")
            .first()
        )
        sac = (getattr(obj, "service_sac_code", "") or "").strip() if obj else ""
        return sac or default_sac
    except Exception:
        return default_sac

import json
from datetime import date
from decimal import Decimal
from django.apps import apps
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
from apps.professional_network.models.service_desk import AMCContract, InstallationReport, ServiceCall


def _parse_date(val, fallback=None):
    if not val:
        return fallback
    try:
        return date.fromisoformat(str(val)[:10])
    except Exception:
        return fallback



def _pack_call_meta(payload):
    tags = []
    for key, label in (
        ("machine_source", "SRC"),
        ("billing_to", "BILL"),
        ("service_type", "TYPE"),
        ("caller_name", "CALLER"),
        ("work_done", "WORK"),
    ):
        val = str(payload.get(key) or "").strip()
        if val:
            tags.append(f"{label}:{val}")
    return ("[" + " | ".join(tags) + "] ") if tags else ""

def _dec(val, default="0.00"):
    try:
        if val in (None, ""):
            return Decimal(default)
        return Decimal(str(val))
    except Exception:
        return Decimal(default)


def _create_sales_invoice(user, customer_name, lines, notes=""):
    """Create a real ERPSalesDocument (INVOICE) dynamically matching its schema fields."""
    ERPSalesDocument = apps.get_model("taxes", "ERPSalesDocument")
    last = ERPSalesDocument.objects.filter(owner=user).order_by("-id").first()
    seq = (last.id + 1) if last else 1
    doc_number = f"SRV-INV-{seq:04d}"
    while ERPSalesDocument.objects.filter(owner=user, doc_number=doc_number).exists():
        seq += 1
        doc_number = f"SRV-INV-{seq:04d}"

    subtotal = Decimal("0.00")
    tax_total = Decimal("0.00")
    for ln in lines:
        amt = _dec(ln.get("qty", 1)) * _dec(ln.get("rate", 0))
        tax = (amt * _dec(ln.get("gst_rate", 18))) / Decimal("100")
        subtotal += amt
        tax_total += tax
    grand_total = (subtotal + tax_total).quantize(Decimal("0.01"))

    field_names = {f.name for f in ERPSalesDocument._meta.fields}
    kwargs = {
        "owner": user,
        "doc_type": "INVOICE",
        "doc_number": doc_number,
        "party_name": customer_name or "Customer",
    }
    if "doc_date" in field_names:
        kwargs["doc_date"] = date.today()
    if "status" in field_names:
        kwargs["status"] = "OPEN"
    if "subtotal" in field_names:
        kwargs["subtotal"] = subtotal.quantize(Decimal("0.01"))
    if "tax_total" in field_names:
        kwargs["tax_total"] = tax_total.quantize(Decimal("0.01"))
    if "gst_total" in field_names:
        kwargs["gst_total"] = tax_total.quantize(Decimal("0.01"))
    if "grand_total" in field_names:
        kwargs["grand_total"] = grand_total
    if "balance" in field_names:
        kwargs["balance"] = grand_total
    if "balance_due" in field_names:
        kwargs["balance_due"] = grand_total
    if "notes" in field_names:
        kwargs["notes"] = notes
    if "items_json" in field_names:
        kwargs["items_json"] = lines
    elif "line_items" in field_names:
        kwargs["line_items"] = lines
    elif "items" in field_names:
        kwargs["items"] = lines

    return ERPSalesDocument.objects.create(**kwargs)


DESK_TYPE_META = {
    "CALL": ("Service Call Register", "New Service Call", "Log breakdown, warranty, or paid service calls anytime.", "calls"),
    "REPORT": ("Service Reports", "New Service Report", "Completed field visits, timesheet, parts used, and customer sign-off.", "report"),
    "INSTALLATION": ("Installations", "New Installation Report", "One-time machine commissioning & warranty birth.", "installations"),
    "AMC": ("AMC Contracts", "New AMC Contract", "Annual maintenance contracts, renewals, and visit tracking.", "amc"),
}

def _resolve_desk_type(request):
    raw = (request.GET.get("type") or request.GET.get("tab") or "").strip().upper()
    alias = {
        "CALL": "CALL", "CALLS": "CALL", "SERVICE_CALL": "CALL", "PAID": "CALL", "WARRANTY": "CALL",
        "REPORT": "REPORT", "REPORTS": "REPORT", "SERVICE_REPORT": "REPORT",
        "INST": "INSTALLATION", "INSTALLATION": "INSTALLATION", "INSTALLATIONS": "INSTALLATION",
        "AMC": "AMC", "AMCS": "AMC",
    }
    return alias.get(raw, "")


DESK_SLUG_MAP = {
    "CALL": "calls",
    "INSTALLATION": "installations",
    "REPORT": "reports",
    "AMC": "amc",
}


@login_required
def service_desk_workspace_view(request, forced_type=None):
    if not forced_type:
        _slug = DESK_SLUG_MAP.get(_resolve_desk_type(request), "calls")
        return redirect(f"/api/v1/professional_network/portal/desk/{_slug}/")
    from apps.finances.services.overview_insights_service import get_service_desk_insights
    dtype = forced_type
    meta = DESK_TYPE_META.get(dtype)
    slug = DESK_SLUG_MAP.get(dtype)
    ctx = {
        "insights": get_service_desk_insights(request.user),
        "desk_type": dtype,
        "desk_title": meta[0] if meta else "Service Desk (Warranty, AMC & Calls)",
        "desk_subtitle": meta[2] if meta else "Split by workflow: Installation & AMC (one-time) · Service Calls & Reports (daily).",
        "desk_tab_key": meta[3] if meta else "",
        "desk_add_label": meta[1] if meta else "New Service Entry",
        "desk_new_url": f"/api/v1/professional_network/portal/desk/{slug}/new/" if slug else "/api/v1/professional_network/portal/desk/new/",
    }
    _tpl_map = {
        "CALL": "professional_network/desk_calls_workspace.html",
        "INSTALLATION": "professional_network/desk_installations_workspace.html",
        "REPORT": "professional_network/desk_reports_workspace.html",
        "AMC": "professional_network/desk_amc_workspace.html",
    }
    tpl = _tpl_map.get(dtype, "professional_network/service_desk_workspace.html")
    return render(request, tpl, ctx)


@login_required
def service_desk_form_view(request, forced_type=None):
    if not forced_type:
        _slug = DESK_SLUG_MAP.get(_resolve_desk_type(request), "calls")
        return redirect(f"/api/v1/professional_network/portal/desk/{_slug}/new/")
    dtype = forced_type
    meta = DESK_TYPE_META.get(dtype)
    slug = DESK_SLUG_MAP.get(dtype)
    return render(request, "professional_network/service_desk_form.html", {
        "locked_type": dtype,
        "form_title": meta[1] if meta else "Service Desk Entry",
        "form_subtitle": meta[2] if meta else "Create Service Call, Installation, Service Report, or AMC Contract.",
        "back_label": meta[0] if meta else "Service Desk",
        "back_url": f"/api/v1/professional_network/portal/desk/{slug}/" if slug else "/api/v1/professional_network/portal/desk/",
    })


@csrf_exempt
@login_required
def service_desk_api(request):
    if request.POST.get("action") == "create_dc" or request.GET.get("action") == "create_dc":
        rtype = request.POST.get("record_type") or request.GET.get("record_type") or "service_call"
        rid = request.POST.get("record_id") or request.GET.get("record_id")
        if not rid:
            return JsonResponse({"ok": False, "error": "Missing record_id"}, status=400)
        return _create_or_get_dc_for_record(request, rtype, int(rid))

    if request.POST.get("action") == "create_dc" or request.GET.get("action") == "create_dc":
        rtype = request.POST.get("record_type") or request.GET.get("record_type") or "service_call"
        rid = request.POST.get("record_id") or request.GET.get("record_id")
        if not rid:
            return JsonResponse({"ok": False, "error": "Missing record_id"}, status=400)
        return _create_or_get_dc_for_record(request, rtype, int(rid))

    user = request.user
    ERPItem = apps.get_model("taxes", "ERPItem")

    if request.method == "GET":
        installations = [
            {
                "id": x.id,
                "report_no": x.report_no,
                "customer_name": x.customer_name,
                "customer_phone": x.customer_phone,
                "product_name": x.product_name,
                "serial_number": x.serial_number,
                "supply_source": getattr(x, "supply_source", "OUR_SUPPLY"),
            "vendor_name": getattr(x, "vendor_name", ""),
            "sales_doc_no": x.sales_doc_no,
                "installed_on": str(x.installed_on),
                "warranty_months": x.warranty_months,
                "warranty_end_date": str(x.warranty_end_date or ""),
                "is_under_warranty": x.is_under_warranty,
                "technician_name": x.technician_name,
                "status": x.status,
            }
            for x in InstallationReport.objects.filter(owner=user)[:200]
        ]
        amcs = [
            {
                "id": x.id,
                "contract_no": x.contract_no,
                "customer_name": x.customer_name,
                "customer_phone": x.customer_phone,
                "product_name": x.product_name,
                "serial_number": x.serial_number,
                "start_date": str(x.start_date),
                "end_date": str(x.end_date or ""),
                "contract_amount": float(x.contract_amount),
                "visits_allowed": x.visits_allowed,
                "visits_used": x.visits_used,
                "visits_remaining": x.visits_remaining,
                "is_valid_cover": x.is_valid_cover,
                "status": x.status,
                "invoice_doc_no": x.invoice_doc_no,
            }
            for x in AMCContract.objects.filter(owner=user)[:200]
        ]
        calls = [
            {
                "id": x.id,
                "call_no": x.call_no,
                "call_type": x.call_type,
                "customer_name": x.customer_name,
                "customer_phone": x.customer_phone,
                "product_name": x.product_name,
                "serial_number": x.serial_number,
                "sales_doc_no": x.sales_doc_no,
                "complaint": x.complaint,
                "technician_name": x.technician_name,
                "service_charge": float(x.service_charge),
                "spare_name": x.spare_name,
                "spare_qty": float(x.spare_qty),
                "spare_amount": float(x.spare_amount),
                "gst_rate": float(x.gst_rate),
                "grand_total": float(x.grand_total),
                "status": x.status,
                "invoice_doc_no": x.invoice_doc_no,
            }
            for x in ServiceCall.objects.filter(owner=user)[:200]
        ]
        erp_items = [
            {
                "id": it.id,
                "name": it.name,
                "sku": it.sku,
                "sale_price": float(it.sale_price),
                "gst_rate": float(it.gst_rate),
                "stock_qty": float(it.stock_qty),
            }
            for it in ERPItem.objects.filter(owner=user).order_by("name")[:300]
        ]
        ERPParty = apps.get_model("taxes", "ERPParty")
        ERPSalesDocument = apps.get_model("taxes", "ERPSalesDocument")
        def _party_addr(p):
            base = (getattr(p, "address", "") or getattr(p, "billing_address", "") or getattr(p, "shipping_address", "") or "").strip()
            parts = [base] if base else []
            for fn in ("city", "state", "pincode"):
                v = str(getattr(p, fn, "") or "").strip()
                if v and v.lower() not in " ".join(parts).lower():
                    parts.append(v)
            return ", ".join(parts)

        customers = [
            {"id": p.id, "name": p.name, "phone": p.phone or "", "address": _party_addr(p)}
            for p in ERPParty.objects.filter(owner=user).order_by("name")[:300]
        ]
        # Merge Marketplace Catalogue products into erp_items for machine/part picklists
        try:
            Catalogue = apps.get_model("core_catalogs", "CoreCatalogProfile")
            seen_names = {str(it.get("name") or "").strip().lower() for it in erp_items}
            cat_qs = Catalogue.objects.all().order_by("name")[:300]
            if not getattr(user, "is_superuser", False) and hasattr(Catalogue, "owner"):
                cat_qs = Catalogue.objects.filter(owner=user).order_by("name")[:300]
            for c in cat_qs:
                nm = str(getattr(c, "name", "") or "").strip()
                if not nm or nm.lower() in seen_names:
                    continue
                seen_names.add(nm.lower())
                erp_items.append({
                    "id": f"cat-{c.id}",
                    "name": nm,
                    "sku": str(getattr(c, "sku", "") or getattr(c, "code", "") or "").strip(),
                    "sale_price": float(getattr(c, "base_price", 0) or 0),
                    "gst_rate": float(getattr(c, "gst_rate", 0) or 0),
                    "stock_qty": 0.0,
                    "source": "CATALOGUE",
                })
        except Exception:
            pass
        invoices = [
            {"doc_number": d.doc_number, "party_name": d.party_name or ""}
            for d in ERPSalesDocument.objects.filter(owner=user).order_by("-id")[:200]
        ]
        tech_set = set()
        for t in (x["technician_name"] for x in installations if x.get("technician_name")):
            tech_set.add(t.strip())
        for t in (x.technician_name for x in ServiceCall.objects.filter(owner=user)[:200] if getattr(x, "technician_name", "")):
            tech_set.add(t.strip())
        technicians = sorted(t for t in tech_set if t)

        return JsonResponse({
            "ok": True,
            "installations": installations,
            "amcs": amcs,
            "calls": calls,
            "erp_items": erp_items,
            "customers": customers,
            "invoices": invoices,
            "technicians": technicians,
            "counts": {
                "all": len(installations) + len(amcs) + len(calls),
                "installations": len(installations),
                "warranty": sum(1 for c in calls if c["call_type"] == "WARRANTY"),
                "amc": len(amcs),
                "paid": sum(1 for c in calls if c["call_type"] in ("PAID_CALL", "OUTSIDE_PRODUCT")),
            },
        })

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    action = payload.get("action", "")

    with transaction.atomic():
        edit_id = str(payload.get("edit_id") or "").strip()
        if edit_id.isdigit() and action in ("create_call", "create_installation", "create_amc"):
            edit_pk = int(edit_id)
            if action == "create_call":
                obj = ServiceCall.objects.filter(owner=user, id=edit_pk).first()
                if obj:
                    for k in ("call_type", "customer_name", "customer_phone", "product_name", "serial_number", "sales_doc_no", "technician_name", "complaint", "status"):
                        if k in payload and payload.get(k) not in (None, ""):
                            setattr(obj, k, str(payload.get(k)).strip())
                    if "service_charge" in payload:
                        obj.service_charge = _dec(payload.get("service_charge"), "0.00")
                    if "gst_rate" in payload:
                        obj.gst_rate = _dec(payload.get("gst_rate"), "18.00")
                    obj.save()
                    return JsonResponse({"ok": True, "id": obj.id, "updated": True})
            elif action == "create_installation":
                obj = InstallationReport.objects.filter(owner=user, id=edit_pk).first()
                if obj:
                    for k in ("customer_name", "customer_phone", "site_address", "supply_source", "vendor_name", "sales_doc_no", "product_name", "serial_number", "technician_name", "checklist_notes", "status"):
                        if k in payload and payload.get(k) not in (None, ""):
                            setattr(obj, k, str(payload.get(k)).strip())
                    if payload.get("installed_on"):
                        obj.installed_on = _parse_date(payload.get("installed_on"), obj.installed_on)
                    if payload.get("warranty_months") not in (None, ""):
                        try:
                            obj.warranty_months = int(payload.get("warranty_months"))
                        except Exception:
                            pass
                    obj.save()
                    return JsonResponse({"ok": True, "id": obj.id, "updated": True})
            elif action == "create_amc":
                obj = AMCContract.objects.filter(owner=user, id=edit_pk).first()
                if obj:
                    for k in ("customer_name", "customer_phone", "product_name", "serial_number", "status"):
                        if k in payload and payload.get(k) not in (None, ""):
                            setattr(obj, k, str(payload.get(k)).strip())
                    if payload.get("start_date"):
                        obj.start_date = _parse_date(payload.get("start_date"), obj.start_date)
                    if payload.get("end_date"):
                        obj.end_date = _parse_date(payload.get("end_date"), obj.end_date)
                    if "contract_amount" in payload:
                        obj.contract_amount = _dec(payload.get("contract_amount"), "0.00")
                    if payload.get("visits_allowed") not in (None, ""):
                        try:
                            obj.visits_allowed = int(payload.get("visits_allowed"))
                        except Exception:
                            pass
                    obj.save()
                    return JsonResponse({"ok": True, "id": obj.id, "updated": True})

        if action == "create_installation":
            _supply = str(payload.get("supply_source") or "OUR_SUPPLY").strip() or "OUR_SUPPLY"
            _raw_extra = payload.get("extra_machines_json") or payload.get("extra_machines") or "[]"
            if isinstance(_raw_extra, str):
                try:
                    _extra = json.loads(_raw_extra or "[]")
                except Exception:
                    _extra = []
            elif isinstance(_raw_extra, list):
                _extra = _raw_extra
            else:
                _extra = []
            _first_m = next((m for m in _extra if isinstance(m, dict) and str(m.get("product_name") or "").strip()), {})
            _prod_name = (payload.get("product_name") or "").strip() or str(_first_m.get("product_name") or "").strip() or "Machine"
            _serial_no = (payload.get("serial_number") or "").strip() or str(_first_m.get("serial_no") or "").strip()
            _raw_warr = payload.get("warranty_months")
            if _supply in ("OTHER_SUPPLY", "EXISTING_MACHINE"):
                _warr_months = 0
            elif _raw_warr in (None, ""):
                _warr_months = int(_first_m.get("warranty_months") or 12)
            else:
                _warr_months = int(_raw_warr)
            _notes = (payload.get("checklist_notes") or "").strip()
            _ref_extra = (payload.get("other_supplier_ref") or payload.get("existing_ref") or "").strip()
            if _ref_extra and _ref_extra not in _notes:
                _notes = f"Ref: {_ref_extra}" + (f" | {_notes}" if _notes else "")
            # Enforce unique Serial No & QR Code per owner (Model No may repeat)
            from apps.professional_network.models.service_desk import InstalledMachine as _IM_CHK
            _seen_sn, _seen_qr = set(), set()
            _chk_rows = []
            _explicit_sn = (payload.get("serial_number") or "").strip()
            if _explicit_sn:
                _chk_rows.append((_explicit_sn, ""))
            for _m in _extra:
                if isinstance(_m, dict):
                    _chk_rows.append((str(_m.get("serial_no") or "").strip(), str(_m.get("existing_qr_data") or "").strip()))
            for _sn, _qr in _chk_rows:
                if _sn:
                    _sn_l = _sn.lower()
                    if _sn_l in _seen_sn:
                        return JsonResponse({"ok": False, "error": f"Already added: Duplicate serial number '{_sn}' in this form."}, status=400)
                    _seen_sn.add(_sn_l)
                    _dup_m = _IM_CHK.objects.select_related("report").filter(report__owner=user, serial_no__iexact=_sn).first()
                    if _dup_m:
                        return JsonResponse({"ok": False, "error": f"Already added: Serial number '{_sn}' exists in {_dup_m.report.report_no} ({_dup_m.report.customer_name})."}, status=400)
                    _dup_r = InstallationReport.objects.filter(owner=user, serial_number__iexact=_sn).first()
                    if _dup_r:
                        return JsonResponse({"ok": False, "error": f"Already added: Serial number '{_sn}' exists in {_dup_r.report_no} ({_dup_r.customer_name})."}, status=400)
                if _qr:
                    _qr_l = _qr.lower()
                    if _qr_l in _seen_qr:
                        return JsonResponse({"ok": False, "error": f"Already added: Duplicate QR code '{_qr}' in this form."}, status=400)
                    _seen_qr.add(_qr_l)
                    _dup_q = _IM_CHK.objects.select_related("report").filter(report__owner=user, existing_qr_data__iexact=_qr).first()
                    if _dup_q:
                        return JsonResponse({"ok": False, "error": f"Already added: QR code '{_qr}' exists in {_dup_q.report.report_no} ({_dup_q.report.customer_name})."}, status=400)

            obj = InstallationReport.objects.create(
                owner=user,
                customer_name=(payload.get("customer_name") or "").strip() or "Customer",
                customer_phone=(payload.get("customer_phone") or "").strip(),
                site_address=(payload.get("site_address") or "").strip(),
                supply_source=_supply,
                vendor_name=(payload.get("vendor_name") or "").strip(),
                sales_doc_no=(payload.get("sales_doc_no") or "").strip(),
                product_name=_prod_name,
                serial_number=_serial_no,
                installed_on=_parse_date(payload.get("installed_on"), date.today()),
                warranty_months=_warr_months,
                technician_name=(payload.get("technician_name") or "").strip(),
                checklist_notes=_notes,
                status=(payload.get("status") or "INSTALLED").strip() or "INSTALLED",
            )
            # Save extra machines into InstalledMachine (with auto QR machine_code)
            _created_machines = []
            try:
                from apps.professional_network.models.service_desk import InstalledMachine as _IM
                for _m in _extra:
                    if isinstance(_m, dict) and str(_m.get("product_name") or "").strip():
                        _mw = 0 if _supply in ("OTHER_SUPPLY", "EXISTING_MACHINE") else int(_m.get("warranty_months") or 0)
                        _created_machines.append(_IM.objects.create(
                            report=obj,
                            product_name=str(_m["product_name"]).strip(),
                            model_no=str(_m.get("model_no") or "").strip(),
                            serial_no=str(_m.get("serial_no") or "").strip(),
                            installation_date=obj.installed_on,
                            warranty_months=_mw,
                            existing_qr_data=str(_m.get("existing_qr_data") or "").strip(),
                        ))
                if not _created_machines:
                    _created_machines.append(_IM.objects.create(
                        report=obj,
                        product_name=obj.product_name,
                        serial_no=obj.serial_number,
                        installation_date=obj.installed_on,
                        warranty_months=obj.warranty_months,
                    ))
            except Exception:
                pass

            # Bi-directional sync: Installation <-> Call Register (no duplicate)
            _linked_call = None
            _linked_call_id = payload.get("linked_call_id")
            if _linked_call_id:
                try:
                    _linked_call = ServiceCall.objects.filter(owner=user, id=int(_linked_call_id)).first()
                except Exception:
                    _linked_call = None
            if not _linked_call:
                _sync_status = "COMPLETED" if obj.status in ("INSTALLED", "SIGNED_OFF") else "OPEN"
                _linked_call = ServiceCall.objects.create(
                    owner=user,
                    record_kind="CALL",
                    source="INSTALLATION",
                    call_type="WARRANTY" if _warr_months > 0 else "OUTSIDE_PRODUCT",
                    customer_name=obj.customer_name,
                    customer_phone=obj.customer_phone,
                    product_name=obj.product_name,
                    serial_number=obj.serial_number,
                    sales_doc_no=obj.sales_doc_no,
                    complaint=f"Installation Report {obj.report_no}",
                    technician_name=obj.technician_name,
                    status=_sync_status,
                )
            if _created_machines:
                _linked_call.machines.add(*_created_machines)
            obj.linked_call = _linked_call
            obj.save(update_fields=["linked_call"])
            return JsonResponse({
                "ok": True,
                "id": obj.id,
                "report_no": obj.report_no,
                "warranty_end_date": str(obj.warranty_end_date),
                "linked_call_id": _linked_call.id,
                "linked_call_no": _linked_call.call_no,
                "machine_count": len(_created_machines),
            })

        if action == "create_amc":
            inst_id = (payload.get("installation_report_id") or "").strip()
            inst_obj = None
            if inst_id:
                try:
                    inst_obj = InstallationReport.objects.filter(owner=user, id=int(inst_id)).first()
                except Exception:
                    inst_obj = None
            cname = (payload.get("customer_name") or "").strip() or (inst_obj.customer_name if inst_obj else "")
            if not cname:
                return JsonResponse({"ok": False, "error": "Customer Name is required."}, status=400)

            obj = AMCContract.objects.create(
                owner=user,
                installation_report=inst_obj,
                customer_name=cname,
                customer_phone=(payload.get("customer_phone") or "").strip() or (inst_obj.customer_phone if inst_obj else ""),
                product_name=(payload.get("product_name") or "").strip() or (inst_obj.product_name if inst_obj else ""),
                serial_number=(payload.get("serial_number") or "").strip() or (inst_obj.serial_number if inst_obj else ""),
                start_date=_parse_date(payload.get("start_date"), date.today()),
                end_date=_parse_date(payload.get("end_date"), None),
                contract_amount=_dec(payload.get("contract_amount")),
                visits_allowed=0,  # Unlimited AMC visits
            )
            from apps.professional_network.models.service_desk import InstalledMachine as _IM
            raw_mids = payload.get("machine_ids") or []
            if isinstance(raw_mids, str):
                try:
                    raw_mids = json.loads(raw_mids or "[]")
                except Exception:
                    raw_mids = []
            valid_mids = [int(x) for x in raw_mids if str(x).isdigit()]
            if valid_mids:
                obj.machines.set(_IM.objects.filter(report__owner=user, id__in=valid_mids))
            elif inst_obj:
                obj.machines.set(inst_obj.machines.all())
            return JsonResponse({
                "ok": True,
                "id": obj.id,
                "contract_no": obj.contract_no,
                "installation_report_no": inst_obj.report_no if inst_obj else "",
                "machine_count": obj.machines.count(),
            })

        if action == "create_call":
            call_type = payload.get("call_type") or "PAID_CALL"
            amc_obj = None
            service_charge = _dec(payload.get("service_charge"))
            if call_type == "WARRANTY":
                service_charge = Decimal("0.00")
            elif call_type == "AMC":
                amc_id = payload.get("amc_contract_id")
                if amc_id:
                    amc_obj = AMCContract.objects.filter(owner=user, id=amc_id).first()
                if amc_obj and amc_obj.is_valid_cover:
                    service_charge = Decimal("0.00")
                    amc_obj.visits_used += 1
                    amc_obj.save()
                else:
                    call_type = "PAID_CALL"  # AMC expired / visits exhausted -> paid call

            spare_item_id = payload.get("spare_item_id") or None
            spare_name = (payload.get("spare_name") or "").strip()
            spare_qty = _dec(payload.get("spare_qty"))
            spare_amount = _dec(payload.get("spare_amount"))
            if spare_item_id and spare_qty > 0:
                item = ERPItem.objects.filter(owner=user, id=int(spare_item_id)).first()
                if item:
                    spare_name = item.name
                    if spare_amount <= 0:
                        spare_amount = item.sale_price * spare_qty
                    item.stock_qty = max(Decimal("0.000"), (item.stock_qty or Decimal("0.000")) - spare_qty)
                    item.save(update_fields=["stock_qty"])

            _record_kind = str(payload.get("record_kind") or "CALL").upper()
            if _record_kind not in ("CALL", "REPORT"):
                _record_kind = "CALL"
            _source = str(payload.get("source") or "DIRECT").upper()
            if _source not in ("DIRECT", "INSTALLATION", "VISIT_REPORT", "ENQUIRY"):
                _source = "DIRECT"
            _init_status = str(payload.get("status") or ("COMPLETED" if _record_kind == "REPORT" else "OPEN")).upper()
            if _init_status not in ("OPEN", "ASSIGNED", "IN_PROGRESS", "PENDING_SPARES", "COMPLETED", "BILLED"):
                _init_status = "COMPLETED" if _record_kind == "REPORT" else "OPEN"

            obj = ServiceCall.objects.create(
                owner=user,
                record_kind=_record_kind,
                source=_source,
                call_type=call_type,
                customer_name=(payload.get("customer_name") or "").strip() or "Customer",
                customer_phone=(payload.get("customer_phone") or "").strip(),
                product_name=(payload.get("product_name") or "").strip() or "Product",
                serial_number=(payload.get("serial_number") or "").strip(),
                sales_doc_no=(payload.get("sales_doc_no") or "").strip(),
                amc_contract=amc_obj,
                complaint=(payload.get("complaint") or "").strip(),
                work_done_notes=(payload.get("work_done_notes") or "").strip(),
                pending_reason=(payload.get("pending_reason") or "").strip(),
                technician_signature=(payload.get("technician_signature") or "").strip(),
                customer_signature=(payload.get("customer_signature") or "").strip(),
                technician_name=(payload.get("technician_name") or "").strip(),
                service_charge=service_charge,
                spare_item_id=int(spare_item_id) if spare_item_id else None,
                spare_name=spare_name,
                spare_qty=spare_qty,
                spare_amount=spare_amount,
                gst_rate=_dec(payload.get("gst_rate"), "18.00"),
                status=_init_status,
            )

            # Attach multiple machines (M2M)
            from apps.professional_network.models.service_desk import InstalledMachine as _IM
            raw_mids = payload.get("machine_ids") or []
            if isinstance(raw_mids, str):
                try:
                    raw_mids = json.loads(raw_mids or "[]")
                except Exception:
                    raw_mids = []
            valid_mids = [int(x) for x in raw_mids if str(x).isdigit()]
            if valid_mids:
                obj.machines.set(_IM.objects.filter(report__owner=user, id__in=valid_mids))

            # If Visit Report: link multiple existing Calls AND auto-create unlogged Calls
            _auto_created_calls = []
            _linked_count = 0
            if _record_kind == "REPORT":
                raw_lc = payload.get("linked_call_ids") or []
                if isinstance(raw_lc, str):
                    try:
                        raw_lc = json.loads(raw_lc or "[]")
                    except Exception:
                        raw_lc = []
                for entry in raw_lc:
                    cid = entry.get("id") if isinstance(entry, dict) else entry
                    cstatus = (entry.get("status") if isinstance(entry, dict) else None) or _init_status
                    if str(cid).isdigit():
                        lc_obj = ServiceCall.objects.filter(owner=user, id=int(cid)).first()
                        if lc_obj and lc_obj.id != obj.id:
                            obj.linked_calls.add(lc_obj)
                            if cstatus in ("OPEN", "ASSIGNED", "IN_PROGRESS", "PENDING_SPARES", "COMPLETED", "BILLED"):
                                lc_obj.status = cstatus
                                lc_obj.save(update_fields=["status"])
                            _linked_count += 1

                raw_new = payload.get("new_calls") or []
                if isinstance(raw_new, str):
                    try:
                        raw_new = json.loads(raw_new or "[]")
                    except Exception:
                        raw_new = []
                for nc in raw_new:
                    if not isinstance(nc, dict):
                        continue
                    nc_issue = str(nc.get("complaint") or nc.get("issue") or "").strip()
                    nc_prod = str(nc.get("product_name") or obj.product_name or "Product").strip()
                    if not nc_issue and not nc_prod:
                        continue
                    nc_status = str(nc.get("status") or _init_status).upper()
                    if nc_status not in ("OPEN", "ASSIGNED", "IN_PROGRESS", "PENDING_SPARES", "COMPLETED", "BILLED"):
                        nc_status = _init_status
                    new_c = ServiceCall.objects.create(
                        owner=user,
                        record_kind="CALL",
                        source="VISIT_REPORT",
                        call_type=call_type,
                        customer_name=obj.customer_name,
                        customer_phone=obj.customer_phone,
                        product_name=nc_prod,
                        serial_number=str(nc.get("serial_number") or obj.serial_number).strip(),
                        amc_contract=amc_obj,
                        complaint=nc_issue or f"Logged from Visit Report {obj.call_no}",
                        technician_name=obj.technician_name,
                        status=nc_status,
                    )
                    if valid_mids:
                        new_c.machines.set(obj.machines.all())
                    obj.linked_calls.add(new_c)
                    _auto_created_calls.append(new_c.call_no)
                    _linked_count += 1

            return JsonResponse({
                "ok": True,
                "id": obj.id,
                "call_no": obj.call_no,
                "call_type": obj.call_type,
                "record_kind": obj.record_kind,
                "linked_call_count": _linked_count,
                "auto_created_calls": _auto_created_calls,
            })

        if action == "invoice_call":
            call = ServiceCall.objects.filter(owner=user, id=int(payload.get("id"))).first()
            if not call:
                return JsonResponse({"ok": False, "error": "Call not found"}, status=404)
            if call.invoice_doc_no:
                return JsonResponse({"ok": True, "invoice_doc_no": call.invoice_doc_no, "already_invoiced": True})
            if call.grand_total <= 0:
                return JsonResponse({"ok": False, "error": "Amount is ₹0 (Warranty/AMC covered). Add spares or service charge to invoice."}, status=400)
            lines = []
            svc_sac = _lookup_service_sac_code(request.user, call.product_name)
            if call.service_charge > 0:
                lines.append({"name": f"Service Charge - {call.call_no} ({call.product_name})", "qty": 1, "rate": float(call.service_charge), "gst_rate": float(call.gst_rate), "hsn_sac_code": svc_sac, "sac_code": svc_sac})
            if call.spare_amount > 0:
                lines.append({"name": f"Spare: {call.spare_name or 'Parts'} ({call.call_no})", "qty": float(call.spare_qty or 1), "rate": float(call.spare_amount / max(call.spare_qty or Decimal("1"), Decimal("1"))), "gst_rate": float(call.gst_rate)})
            inv = _create_sales_invoice(user, call.customer_name, lines, notes=f"Service Call {call.call_no}")
            call.invoice_doc_no = inv.doc_number
            call.status = "BILLED"
            call.save(update_fields=["invoice_doc_no", "status"])
            return JsonResponse({"ok": True, "invoice_doc_no": inv.doc_number})

        if action == "invoice_amc":
            amc = AMCContract.objects.filter(owner=user, id=int(payload.get("id"))).first()
            if not amc:
                return JsonResponse({"ok": False, "error": "AMC not found"}, status=404)
            if amc.invoice_doc_no:
                return JsonResponse({"ok": True, "invoice_doc_no": amc.invoice_doc_no, "already_invoiced": True})
            lines = [{"name": f"AMC Contract {amc.contract_no} - {amc.product_name}", "qty": 1, "rate": float(amc.contract_amount), "gst_rate": 18.0}]
            inv = _create_sales_invoice(user, amc.customer_name, lines, notes=f"AMC {amc.contract_no}")
            amc.invoice_doc_no = inv.doc_number
            amc.save(update_fields=["invoice_doc_no"])
            return JsonResponse({"ok": True, "invoice_doc_no": inv.doc_number})

        if action == "delete":
            kind = str(payload.get("kind") or "").strip().lower()
            obj_id = int(payload.get("id"))
            model_map = {
                "installation": InstallationReport,
                "installations": InstallationReport,
                "amc": AMCContract,
                "call": ServiceCall,
                "report": ServiceCall,
            }
            cls = model_map.get(kind)
            if cls:
                qs = cls.objects.all() if getattr(user, "is_superuser", False) else cls.objects.filter(owner=user)
                qs.filter(id=obj_id).delete()
                return JsonResponse({"ok": True})

    return JsonResponse({"ok": False, "error": "Unknown action"}, status=400)


# --- AUTO-ADDED: Create / Open Delivery Challan (DC) from Service Desk ---
from decimal import Decimal as _Dec
from django.utils import timezone as _tz
from apps.finances.taxes.models.erp_models import ERPDeliveryChallan as _ERPDC

def _create_or_get_dc_for_record(request, record_type, record_id):
    from django.shortcuts import get_object_or_404
    from apps.professional_network.models.service_desk import InstallationReport, ServiceCall

    if record_type == "installation":
        rec = get_object_or_404(InstallationReport, pk=record_id)
        ref_no = getattr(rec, "report_no", f"INS-{rec.id}")
        party = getattr(rec, "customer", None)
        party_name = getattr(rec, "customer_name", "") or (party.name if party else "")
        items = []
        if hasattr(rec, "machines"):
            for m in rec.machines.all():
                if hasattr(m, "parts_used"):
                    for p in m.parts_used.all():
                        items.append({
                            "name": getattr(p, "part_name", ""),
                            "qty": float(getattr(p, "qty", 1) or 1),
                            "rate": float(getattr(p, "unit_price", 0) or 0),
                            "amount": float((getattr(p, "qty", 1) or 1) * (getattr(p, "unit_price", 0) or 0)),
                        })
    else:
        rec = get_object_or_404(ServiceCall, pk=record_id)
        ref_no = getattr(rec, "call_no", f"SRV-{rec.id}")
        party = getattr(rec, "customer", None)
        party_name = getattr(rec, "customer_name", "") or (party.name if party else "")
        items = []
        if hasattr(rec, "lines"):
            for ln in rec.lines.all():
                if hasattr(ln, "spares"):
                    for s in ln.spares.all():
                        items.append({
                            "name": getattr(s, "part_name", ""),
                            "qty": float(getattr(s, "qty", 1) or 1),
                            "rate": float(getattr(s, "unit_price", 0) or 0),
                            "amount": float((getattr(s, "qty", 1) or 1) * (getattr(s, "unit_price", 0) or 0)),
                        })

    if getattr(rec, "delivery_challan_id", None):
        dc = rec.delivery_challan
        return JsonResponse({
            "ok": True,
            "existing": True,
            "dc_id": dc.id,
            "dc_number": getattr(dc, "dc_number", f"DC-{dc.id}"),
        })

    total_val = sum((_Dec(str(i["amount"])) for i in items), _Dec("0.00"))
    dc_no = f"DC-SD-{ref_no}"
    dc = _ERPDC.objects.create(
        owner=request.user if request.user.is_authenticated else None,
        dc_direction="OUTWARD",
        dc_type="SERVICE_PARTS",
        dc_number=dc_no,
        party=party,
        party_name=party_name,
        dc_date=_tz.localdate(),
        items_json=items,
        total_value=total_val,
        status="OPEN",
        notes=f"Generated from Service Desk {ref_no}",
    )
    rec.delivery_challan = dc
    rec.save(update_fields=["delivery_challan"])

    return JsonResponse({
        "ok": True,
        "existing": False,
        "dc_id": dc.id,
        "dc_number": dc.dc_number,
        "total_value": float(total_val),
    })


def machine_qr_portal_view(request, machine_code):
    """Public mobile-first QR page showing Warranty/AMC + 1-tap Raise Service Call."""
    import uuid
    from datetime import date
    from django.shortcuts import get_object_or_404, render
    from apps.professional_network.models.service_desk import InstalledMachine, AMCContract, ServiceCall

    machine = get_object_or_404(InstalledMachine.objects.select_related("report", "report__owner"), machine_code=machine_code)
    report = machine.report
    today = date.today()
    warranty_active = bool(machine.warranty_end_date and machine.warranty_end_date >= today)
    active_amc = None
    if report:
        active_amc = AMCContract.objects.filter(
            owner=report.owner, status="ACTIVE", end_date__gte=today
        ).filter(installation_report=report).first()
    if not active_amc and machine.serial_no and report:
        active_amc = AMCContract.objects.filter(
            owner=report.owner, status="ACTIVE", end_date__gte=today, serial_number__iexact=machine.serial_no
        ).first()

    created_call = None
    if request.method == "POST" and report:
        cname = (request.POST.get("customer_name") or report.customer_name or "Customer").strip()[:120]
        cphone = (request.POST.get("customer_phone") or report.customer_phone or "").strip()[:30]
        complaint = (request.POST.get("complaint") or "Service Request via Machine QR").strip()[:500]
        created_call = ServiceCall.objects.create(
            owner=report.owner,
            call_no=f"QR-{uuid.uuid4().hex[:6].upper()}",
            call_type="REPAIR",
            customer_name=cname,
            customer_phone=cphone,
            product_name=machine.product_name[:160],
            serial_number=(machine.serial_no or "")[:80],
            amc_contract=active_amc,
            complaint=complaint,
            status="OPEN",
            source="ONLINE",
        )
        created_call.machines.add(machine)
    return render(request, "professional_network/machine_qr_portal.html", {
        "machine": machine,
        "warranty_active": warranty_active,
        "active_amc": active_amc,
        "created_call": created_call,
        "default_name": getattr(report, "customer_name", "") if report else "",
        "default_phone": getattr(report, "customer_phone", "") if report else "",
    })
