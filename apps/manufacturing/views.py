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
from apps.manufacturing.permissions import can_access_manufacturing


def _dec(val, default="0.00"):
    try:
        if val in (None, ""):
            return Decimal(default)
        return Decimal(str(val))
    except Exception:
        return Decimal(default)


MFG_TAB_META = {
    "bom": {
        "ws_title": "BOM Master",
        "search_placeholder": "Search BOM recipe, finished product, raw material...",
        "add_label": "New BOM Recipe",
        "add_url": "manufacturing:manufacturing_bom_new",
        "col_ref": "BOM No",
        "col_party": "Finished Product",
        "col_detail": "Raw Material / Qty",
        "empty_label": "No BOM recipes yet. Click + to add a BOM recipe.",
        "show_dc_bar": False,
    },
    "job_out": {
        "ws_title": "Job Work Out",
        "search_placeholder": "Search Job Work Out DC, Party, Material...",
        "add_label": "New Job Work Out DC",
        "add_url": "manufacturing:manufacturing_job_out_new",
        "col_ref": "DC No",
        "col_party": "Job Worker / Party",
        "col_detail": "Material / Qty",
        "empty_label": "No Job Work Out DCs yet. Click + to create one.",
        "show_dc_bar": True,
    },
    "job_in": {
        "ws_title": "Job Work In",
        "search_placeholder": "Search Job Work In DC, Party, Material...",
        "add_label": "New Job Work In DC",
        "add_url": "manufacturing:manufacturing_job_in_new",
        "col_ref": "DC No",
        "col_party": "Job Worker / Party",
        "col_detail": "Material / Qty",
        "empty_label": "No Job Work In DCs yet. Click + to create one.",
        "show_dc_bar": True,
    },
}


@login_required
def manufacturing_workspace_view(request, forced_tab=None):
    if not can_access_manufacturing(request.user):
        raise PermissionDenied("Manufacturing access required.")
    from apps.finances.services.overview_insights_service import get_manufacturing_insights
    tab = (forced_tab or request.GET.get("tab") or "all").strip().lower()
    meta = MFG_TAB_META.get(tab, {
        "ws_title": "Manufacturing (BOM & Job Work)",
        "search_placeholder": "Search BOM, Job Work DC, Party, Material...",
        "add_label": "New BOM / Job Work",
        "add_url": "manufacturing:manufacturing_new",
        "col_ref": "Ref No",
        "col_party": "Product / Party",
        "col_detail": "Detail",
        "empty_label": "No manufacturing records yet. Click + to add BOM or Job Work DC.",
        "show_dc_bar": True,
    })
    return render(request, "manufacturing/manufacturing_workspace.html", {
        "focus_tab": tab,
        "locked_tab": tab if tab in MFG_TAB_META else "",
        "insights": get_manufacturing_insights(request.user),
        **meta,
    })


@csrf_exempt
@login_required
def manufacturing_api(request):
    if not can_access_manufacturing(request.user):
        return JsonResponse({"ok": False, "error": "Manufacturing access required"}, status=403)
    user = request.user
    ERPBOMItem = apps.get_model("taxes", "ERPBOMItem")
    ERPDeliveryChallan = apps.get_model("taxes", "ERPDeliveryChallan")
    ERPItem = apps.get_model("taxes", "ERPItem")
    ERPParty = apps.get_model("taxes", "ERPParty")

    if request.method == "GET":
        boms = []
        for b in ERPBOMItem.objects.filter(owner=user).order_by("-id")[:200]:
            boms.append({
                "id": b.id,
                "kind": "bom",
                "ref_no": f"BOM-{b.id:04d}",
                "name": getattr(b, "finished_product_name", None) or getattr(b, "name", None) or str(b),
                "component": getattr(b, "raw_material_name", None) or getattr(b, "component_name", "") or "",
                "qty": float(getattr(b, "qty_required", None) or getattr(b, "qty", 1) or 1),
                "status": "ACTIVE",
            })
        challans = []
        for c in ERPDeliveryChallan.objects.filter(owner=user).order_by("-id")[:200]:
            dc_dir = getattr(c, "dc_direction", "OUTWARD")
            challans.append({
                "id": c.id,
                "kind": "job_out" if dc_dir == "OUTWARD" else "job_in",
                "ref_no": getattr(c, "dc_number", f"JW-{c.id:04d}"),
                "dc_direction": dc_dir,
                "party_name": getattr(c, "party_name", "") or "Job Worker",
                "doc_date": str(getattr(c, "dc_date", None) or getattr(c, "doc_date", "") or ""),
                "status": getattr(c, "status", "OPEN"),
            })
        items = [
            {"id": i.id, "name": i.name, "stock_qty": float(i.stock_qty or 0)}
            for i in ERPItem.objects.filter(owner=user).order_by("name")[:300]
        ]
        parties = [
            {"id": p.id, "name": p.name}
            for p in ERPParty.objects.filter(owner=user).order_by("name")[:200]
        ]
        return JsonResponse({
            "ok": True,
            "boms": boms,
            "challans": challans,
            "items": items,
            "parties": parties,
        })

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    action = payload.get("action", "")

    with transaction.atomic():
        if action == "create_bom":
            fnames = {f.name for f in ERPBOMItem._meta.fields}
            kw = {"owner": user}
            name_val = (payload.get("finished_name") or "").strip() or "Finished Product"
            raw_val = (payload.get("raw_name") or "").strip() or "Raw Material"
            qty_val = _dec(payload.get("qty"), "1")
            if "finished_item_id" in fnames and payload.get("finished_item_id"):
                kw["finished_item_id"] = int(payload["finished_item_id"])
            if "raw_item_id" in fnames and payload.get("raw_item_id"):
                kw["raw_item_id"] = int(payload["raw_item_id"])
            if "finished_product_name" in fnames:
                kw["finished_product_name"] = name_val
            elif "name" in fnames:
                kw["name"] = name_val
            if "raw_material_name" in fnames:
                kw["raw_material_name"] = raw_val
            elif "component_name" in fnames:
                kw["component_name"] = raw_val
            if "qty_required" in fnames:
                kw["qty_required"] = qty_val
            elif "qty" in fnames:
                kw["qty"] = qty_val
            obj = ERPBOMItem.objects.create(**kw)
            return JsonResponse({"ok": True, "id": obj.id})

        if action == "create_jobwork":
            fnames = {f.name for f in ERPDeliveryChallan._meta.fields}
            direction = (payload.get("dc_direction") or "OUTWARD").upper()
            last = ERPDeliveryChallan.objects.filter(owner=user).order_by("-id").first()
            seq = (last.id + 1) if last else 1
            prefix = "JWO" if direction == "OUTWARD" else "JWI"
            dc_no = f"{prefix}-U{user.id}-{seq:04d}"
            while ERPDeliveryChallan.objects.filter(owner=user, dc_number=dc_no).exists():
                seq += 1
                dc_no = f"{prefix}-U{user.id}-{seq:04d}"
            kw = {"owner": user, "dc_number": dc_no}
            if "dc_direction" in fnames:
                kw["dc_direction"] = direction
            if "dc_type" in fnames:
                kw["dc_type"] = "JOB_WORK_RETURNABLE"
            if "party_name" in fnames:
                kw["party_name"] = (payload.get("party_name") or "").strip() or "Job Worker"
            if "dc_date" in fnames:
                kw["dc_date"] = date.today()
            elif "doc_date" in fnames:
                kw["doc_date"] = date.today()
            if "status" in fnames:
                kw["status"] = "OPEN"
            if "vehicle_no" in fnames:
                kw["vehicle_no"] = (payload.get("vehicle_no") or "").strip()
            item_id = payload.get("item_id") or None
            qty = _dec(payload.get("qty"), "1")
            item_name = (payload.get("item_name") or "").strip() or "Material"
            if item_id:
                it = ERPItem.objects.filter(owner=user, pk=int(item_id), is_service=False).first()
                if it:
                    item_name = it.name
                    if direction == "OUTWARD":
                        it.stock_qty = max(Decimal("0.000"), (it.stock_qty or Decimal("0.000")) - qty)
                    else:
                        it.stock_qty = (it.stock_qty or Decimal("0.000")) + qty
                    it.save(update_fields=["stock_qty"])
            lines = [{"item_id": int(item_id) if item_id else None, "name": item_name, "qty": float(qty)}]
            if "items_json" in fnames:
                kw["items_json"] = lines
            elif "items" in fnames:
                kw["items"] = lines
            obj = ERPDeliveryChallan.objects.create(**kw)
            return JsonResponse({"ok": True, "id": obj.id, "dc_number": obj.dc_number})

        if action == "mark_returned":
            dc = ERPDeliveryChallan.objects.filter(owner=user, pk=int(payload.get("id"))).first()
            if dc:
                dc.status = "RETURNED"
                dc.save(update_fields=["status"])
                return JsonResponse({"ok": True})

        if action == "delete":
            kind = payload.get("kind")
            if kind == "bom":
                ERPBOMItem.objects.filter(owner=user, pk=int(payload.get("id"))).delete()
            else:
                ERPDeliveryChallan.objects.filter(owner=user, pk=int(payload.get("id"))).delete()
            return JsonResponse({"ok": True})

    return JsonResponse({"ok": False, "error": "Unknown action"}, status=400)


MFG_MODE_META = {
    "bom": ("New BOM Recipe", "bom", "", "/api/v1/manufacturing/portal/bom/", "Back to BOM Master"),
    "job_out": ("New Job Work Out DC", "jw", "OUTWARD", "/api/v1/manufacturing/portal/job-out/", "Back to Job Work Out"),
    "job_in": ("New Job Work In DC", "jw", "INWARD", "/api/v1/manufacturing/portal/job-in/", "Back to Job Work In"),
}


@login_required
def manufacturing_form_view(request, forced_mode=None):
    if not can_access_manufacturing(request.user):
        raise PermissionDenied("Manufacturing access required.")
    ERPItem = apps.get_model("taxes", "ERPItem")
    ERPParty = apps.get_model("taxes", "ERPParty")
    items = ERPItem.objects.filter(owner=request.user).order_by("name")[:300]
    parties = ERPParty.objects.filter(owner=request.user).order_by("name")[:200]
    names = {i.name for i in items if i.name}
    try:
        from apps.catalogs.core_catalogs.models import CoreCatalogProfile
        cqs = CoreCatalogProfile.objects.all()
        if not (request.user.is_superuser or request.user.is_staff):
            cqs = cqs.filter(owner=request.user)
        for nm in cqs.values_list("name", flat=True)[:300]:
            if nm:
                names.add(nm)
    except Exception:
        pass
    mode = (forced_mode or request.GET.get("mode") or "").strip().lower()
    if mode in MFG_MODE_META:
        p_title, lock_mode, lock_dir, back_url, back_label = MFG_MODE_META[mode]
    else:
        p_title, lock_mode, lock_dir, back_url, back_label = (
            "New BOM / Job Work DC", "", "", "/api/v1/manufacturing/portal/", "Back to Manufacturing"
        )
    return render(request, "manufacturing/manufacturing_form.html", {
        "page_title": p_title,
        "active_nav": "manufacturing",
        "forced_mode": mode if mode in MFG_MODE_META else "",
        "lock_mode": lock_mode,
        "lock_dir": lock_dir,
        "back_url": back_url,
        "back_label": back_label,
        "items": items,
        "parties": parties,
        "picker_names": sorted(names),
    })
