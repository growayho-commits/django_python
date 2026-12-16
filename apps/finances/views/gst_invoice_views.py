from decimal import Decimal
from django.apps import apps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.finances.selectors.finance_portal_selectors import FinancePortalSelector
from apps.finances.services.finance_portal_service import FinancePortalService


@login_required
def gst_invoices_view(request):
    is_admin = request.user.is_superuser
    ERPSalesDocument = apps.get_model("taxes", "ERPSalesDocument")
    ERPDeliveryChallan = apps.get_model("taxes", "ERPDeliveryChallan")

    if request.method == "POST":
        action = request.POST.get("action") or "generate_order_gst"
        if action == "consolidate_dcs_to_invoice":
            dc_ids = request.POST.getlist("dc_ids")
            dcs = list(ERPDeliveryChallan.objects.filter(owner=request.user, pk__in=dc_ids, status__in=["OPEN", "PARTIAL"]))
            if not dcs:
                messages.error(request, "Select at least one open Delivery Challan.")
                return redirect("finances:gst_invoices")
            all_items = []
            for dc in dcs:
                for ln in (dc.items_json or []):
                    qty = Decimal(str(ln.get("qty") or 0)) - Decimal(str(ln.get("returned_qty") or 0)) - Decimal(str(ln.get("invoiced_qty") or 0))
                    if qty > 0:
                        ln_copy = dict(ln)
                        ln_copy["qty"] = float(qty)
                        all_items.append(ln_copy)
                        ln["invoiced_qty"] = float(Decimal(str(ln.get("invoiced_qty") or 0)) + qty)
            if all_items:
                first = dcs[0]
                from apps.finances.views.erp_zoho_core_views import _compute_lines, get_or_create_business_profile
                profile = get_or_create_business_profile(request.user)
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
                    notes=f"Consolidated from DCs: {', '.join(x.dc_number for x in dcs)}",
                )
                for dc in dcs:
                    dc.status = "CONVERTED_TO_INVOICE"
                    dc.converted_invoice = inv
                    dc.save(update_fields=["items_json", "status", "converted_invoice"])
                messages.success(request, f"Consolidated Invoice {inv.doc_number} created from {len(dcs)} DC(s)!")
            return redirect("finances:gst_invoices")

        order, invoices = FinancePortalService.generate_gst_if_allowed(
            request.POST.get("order_id"),
            request.user,
            is_admin,
            bool(request.POST.get("is_inter_state")),
            request.POST.get("place_of_supply", "Tamil Nadu").strip() or "Tamil Nadu",
        )
        if invoices is not None:
            messages.success(request, f"{len(invoices)} GST Tax Invoice(s) ready for {order.order_number}.")
        return redirect("finances:gst_invoices")

    invoices, orders = FinancePortalSelector.get_gst_invoices_data(request.user, is_admin)
    erp_invoices = ERPSalesDocument.objects.filter(
        owner=request.user, doc_type__in=["INVOICE", "BILL_OF_SUPPLY", "RETAINER", "CREDIT_NOTE"]
    )[:100]
    open_dcs = ERPDeliveryChallan.objects.filter(owner=request.user, status__in=["OPEN", "PARTIAL"])[:50]
    pos_bills = []
    for m in apps.get_app_config("taxes").get_models():
        if "pos" in m.__name__.lower() and hasattr(m, "bill_number"):
            pos_bills = list(m.objects.filter(owner=request.user).order_by("-id")[:50])
            break
    return render(request, "finances/gst_invoices.html", {
        "invoices": invoices,
        "orders": orders,
        "erp_invoices": erp_invoices,
        "open_dcs": open_dcs,
        "pos_bills": pos_bills,
    })


@login_required
def gst_invoice_print_view(request, pk):
    invoice = FinancePortalSelector.get_invoice_detail(pk)
    return render(request, "finances/gst_invoice_print.html", {"invoice": invoice})
