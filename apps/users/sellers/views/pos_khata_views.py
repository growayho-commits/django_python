from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.users.sellers.models.seller_addons import POSBill, SellerLedgerEntry
from apps.users.sellers.services.pos_khata_service import POSKhataService


@login_required
def pos_khata_view(request):
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_pos_bill":
            try:
                cat_id = request.POST.get("catalogue_id") or None
                custom_name = request.POST.get("custom_item_name", "").strip()
                qty = int(request.POST.get("quantity") or 1)
                unit_price = request.POST.get("unit_price") or "0"
                bill = POSKhataService.create_pos_bill(
                    seller=request.user,
                    customer_name=request.POST.get("customer_name", "").strip(),
                    customer_phone=request.POST.get("customer_phone", "").strip(),
                    payment_mode=request.POST.get("payment_mode", "cash"),
                    items_data=[{"catalogue_id": cat_id, "item_name": custom_name, "quantity": qty, "unit_price": unit_price}],
                    discount_amount=request.POST.get("discount_amount") or "0",
                    paid_amount=request.POST.get("paid_amount", "").strip(),
                )
                messages.success(request, f"Bill {bill.bill_number} created (Total Rs.{bill.total_amount}). Stock synced!")
            except Exception as exc:
                messages.error(request, str(exc))
            return redirect("sellers:pos_khata")

        if action == "add_ledger_entry":
            entry_type = request.POST.get("entry_type", "expense")
            amount = Decimal(str(request.POST.get("amount") or "0"))
            if amount > 0 and entry_type in {"expense", "khata_given", "khata_received", "sale_income"}:
                SellerLedgerEntry.objects.create(
                    seller=request.user,
                    entry_type=entry_type,
                    party_name=request.POST.get("party_name", "").strip() or "General",
                    party_phone=request.POST.get("party_phone", "").strip(),
                    amount=amount,
                    payment_mode=request.POST.get("payment_mode", "cash"),
                    note=request.POST.get("note", "").strip(),
                )
                messages.success(request, "Ledger entry recorded.")
            return redirect("sellers:pos_khata")

    summary = POSKhataService.get_dashboard_summary(request.user)
    catalogues = CoreCatalogProfile.objects.filter(owner=request.user).order_by("name")
    recent_bills = POSBill.objects.filter(seller=request.user).prefetch_related("items")[:15]
    ledger_entries = SellerLedgerEntry.objects.filter(seller=request.user)[:20]
    from apps.finances.services.overview_insights_service import get_pos_khata_insights
    return render(request, "sellers/pos_khata.html", {
        "insights": get_pos_khata_insights(request.user),
        "summary": summary,
        "catalogues": catalogues,
        "recent_bills": recent_bills,
        "ledger_entries": ledger_entries,
    })


@login_required
def pos_bill_new_view(request):
    if request.method == "POST":
        return pos_khata_view(request)
    from apps.catalogs.core_catalogs.models import CoreCatalogProfile
    qs = CoreCatalogProfile.objects.all()
    if not (request.user.is_superuser or request.user.is_staff):
        qs = qs.filter(owner=request.user)
    return render(request, "sellers/pos_bill_form.html", {
        "page_title": "New POS Bill",
        "active_nav": "pos_khata",
        "catalogues": qs.order_by("name")[:300],
    })
