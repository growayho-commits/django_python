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
    return render(request, "purchases/purchase_workspace.html", {
        "focus_doc": (request.GET.get("doc") or "").strip().upper(),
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
            {"id": i.id, "name": i.name, "sku": i.sku, "purchase_price": float(i.purchase_price or 0), "gst_rate": float(i.gst_rate or 0), "stock_qty": float(i.stock_qty or 0)}
            for i in ERPItem.objects.filter(owner=user).order_by("name")[:300]
        ]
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

        # Create PO / Vendor Bill / Debit Note + real-time ERPItem stock increment for Bills
        doc_type = (payload.get("doc_type") or "PO").upper()
        item_id = payload.get("item_id") or None
        item_name = (payload.get("item_name") or "").strip() or "Item"
        qty = _dec(payload.get("qty"), "1")
        rate = _dec(payload.get("rate"), "0")
        gst_rate = _dec(payload.get("gst_rate"), "18")
        subtotal = (qty * rate).quantize(Decimal("0.01"))
        tax = (subtotal * gst_rate / Decimal("100")).quantize(Decimal("0.01"))
        grand = (subtotal + tax).quantize(Decimal("0.01"))

        if item_id and doc_type == "BILL":
            it = ERPItem.objects.filter(owner=user, pk=int(item_id), is_service=False).first()
            if it:
                item_name = it.name
                it.stock_qty = (it.stock_qty or Decimal("0.000")) + qty
                it.save(update_fields=["stock_qty"])

        fnames = {f.name for f in ERPPurchaseDocument._meta.fields}
        prefix = "PO" if doc_type == "PO" else ("DN" if doc_type == "DEBIT_NOTE" else "BILL")
        last = ERPPurchaseDocument.objects.filter(owner=user).order_by("-id").first()
        seq = (last.id + 1) if last else 1
        doc_no = (payload.get("doc_number") or "").strip() or f"{prefix}-U{user.id}-{seq:04d}"
        while ERPPurchaseDocument.objects.filter(owner=user, doc_number=doc_no).exists():
            seq += 1
            doc_no = f"{prefix}-U{user.id}-{seq:04d}"

        line_data = [{"item_id": int(item_id) if item_id else None, "name": item_name, "qty": float(qty), "rate": float(rate), "gst_rate": float(gst_rate)}]
        kw = {
            "owner": user,
            "doc_type": doc_type,
            "doc_number": doc_no,
            "party_name": (payload.get("party_name") or "").strip() or "Vendor",
        }
        if "doc_date" in fnames:
            kw["doc_date"] = date.today()
        if "status" in fnames:
            kw["status"] = "OPEN"
        if "subtotal" in fnames:
            kw["subtotal"] = subtotal
        if "tax_total" in fnames:
            kw["tax_total"] = tax
        if "gst_total" in fnames:
            kw["gst_total"] = tax
        if "grand_total" in fnames:
            kw["grand_total"] = grand
        if "balance" in fnames:
            kw["balance"] = grand
        if "balance_due" in fnames:
            kw["balance_due"] = grand
        if "items_json" in fnames:
            kw["items_json"] = line_data
        elif "line_items" in fnames:
            kw["line_items"] = line_data
        elif "items" in fnames:
            kw["items"] = line_data

        doc = ERPPurchaseDocument.objects.create(**kw)
        return JsonResponse({"ok": True, "id": doc.id, "doc_number": doc.doc_number, "grand_total": float(grand)})
