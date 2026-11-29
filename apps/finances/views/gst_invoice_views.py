from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.finances.selectors.finance_portal_selectors import FinancePortalSelector
from apps.finances.services.finance_portal_service import FinancePortalService


@login_required
def gst_invoices_view(request):
    is_admin = request.user.is_superuser
    if request.method == "POST":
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
    return render(request, "finances/gst_invoices.html", {
        "invoices": invoices,
        "orders": orders,
    })


@login_required
def gst_invoice_print_view(request, pk):
    invoice = FinancePortalSelector.get_invoice_detail(pk)
    return render(request, "finances/gst_invoice_print.html", {"invoice": invoice})
