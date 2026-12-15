from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.users.sellers.models.seller_addons import DropshipOrderForward, SellerPurchaseOrder, ServiceJobCard
from apps.users.sellers.services.erp_toolkit_service import ERPToolkitService


@login_required
def erp_toolkit_view(request):
    return redirect("/api/v1/finances/portal/erp/")
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_po":
            po = ERPToolkitService.create_purchase_order(
                seller=request.user,
                vendor_name=request.POST.get("vendor_name", "").strip(),
                catalogue_id=request.POST.get("catalogue_id") or None,
                item_name=request.POST.get("item_name", ""),
                quantity=request.POST.get("quantity") or 1,
                unit_cost=request.POST.get("unit_cost") or 0,
                serials_text=request.POST.get("serials_text", ""),
                warranty_months=request.POST.get("warranty_months") or 12,
                status=request.POST.get("status", "received"),
            )
            messages.success(request, f"Purchase Order {po.po_number} saved ({po.get_status_display()}).")
            return redirect("sellers:erp_toolkit")

        if action == "create_job":
            job = ERPToolkitService.create_job_card(
                seller=request.user,
                customer_name=request.POST.get("customer_name", "").strip(),
                customer_phone=request.POST.get("customer_phone", "").strip(),
                item_or_serial=request.POST.get("item_or_serial", "").strip(),
                issue_description=request.POST.get("issue_description", "").strip(),
                estimated_cost=request.POST.get("estimated_cost") or 0,
                warranty_covered=bool(request.POST.get("warranty_covered")),
                next_amc_date=request.POST.get("next_amc_date") or None,
            )
            messages.success(request, f"Job Card {job.job_number} created.")
            return redirect("sellers:erp_toolkit")

        if action == "update_job_status":
            job = get_object_or_404(ServiceJobCard, pk=request.POST.get("job_id"), seller=request.user)
            new_st = request.POST.get("status")
            if new_st in {"open", "in_progress", "ready", "delivered"}:
                job.status = new_st
                job.save(update_fields=["status"])
                messages.success(request, f"Job {job.job_number} updated to {job.get_status_display()}.")
            return redirect("sellers:erp_toolkit")

        if action == "request_erp_sync":
            from apps.common.brovex_erp_bridge import BrovexERPBridge
            cname = (request.POST.get("company_name") or "").strip() or getattr(request.user, "username", "Seller Co")
            gstin = (request.POST.get("gstin") or "").strip().upper()
            ind = (request.POST.get("industry_mode") or "wholesale_distribution").strip()
            code = f"BRX{request.user.id:05d}"
            try:
                res = BrovexERPBridge().provision_erp_company(
                    name=cname,
                    code=code,
                    industry_mode=ind,
                    gstin=gstin,
                    brovex_org_id=str(request.user.id),
                    owner_email=getattr(request.user, "email", "") or getattr(request.user, "username", ""),
                    is_manufacturer=bool(request.POST.get("is_manufacturer")),
                    is_trader=bool(request.POST.get("is_trader")),
                    is_service_provider=bool(request.POST.get("is_service_provider")),
                )
                if res.get("ok"):
                    messages.success(request, f"Synced '{res.get('name')}' (Code: {res.get('code')}) to Full Brovex ERP (erp.brovex.in)!")
                else:
                    messages.error(request, f"ERP sync failed: {res.get('error', 'Unknown error')}")
            except Exception as exc:
                messages.error(request, f"ERP sync connection error: {exc}")
            return redirect("sellers:erp_toolkit")

        if action == "create_dropship":
            ds = ERPToolkitService.create_dropship_forward(
                seller=request.user,
                catalogue_id=request.POST.get("catalogue_id") or None,
                customer_name=request.POST.get("customer_name", "").strip(),
                customer_address=request.POST.get("customer_address", "").strip(),
                quantity=request.POST.get("quantity") or 1,
                seller_margin=request.POST.get("seller_margin") or 0,
            )
            messages.success(request, f"Dropship order {ds.reference_code} forwarded to Merchant!")
            return redirect("sellers:erp_toolkit")

    my_catalogues = CoreCatalogProfile.objects.filter(owner=request.user).order_by("name")
    b2b_catalogues = CoreCatalogProfile.objects.filter(approval_status="approved", trade_channel="b2b").order_by("name")[:50]
    purchase_orders = SellerPurchaseOrder.objects.filter(seller=request.user)[:15]
    job_cards = ServiceJobCard.objects.filter(seller=request.user)[:15]
    dropships = DropshipOrderForward.objects.filter(seller=request.user).select_related("catalogue", "merchant_user")[:15]
    from apps.common.brovex_erp_bridge import BrovexErpBridge
    _br = BrovexErpBridge()
    return render(request, "sellers/erp_toolkit.html", {
        "erp_pos_sso_url": _br.build_sso_iframe_url(request.user, "/pipeline/pos/"),
        "erp_finance_sso_url": _br.build_sso_iframe_url(request.user, "/pipeline/finance/"),
        "erp_flow_sso_url": _br.build_sso_iframe_url(request.user, "/review/"),
        "erp_company_sso_url": _br.build_sso_iframe_url(request.user, "/settings/company/"),
        "my_catalogues": my_catalogues,
        "b2b_catalogues": b2b_catalogues,
        "purchase_orders": purchase_orders,
        "job_cards": job_cards,
        "dropships": dropships,
    })


@login_required
def erp_sso_redirect_view(request):
    from apps.common.brovex_erp_bridge import BrovexErpBridge
    next_path = (request.GET.get("next") or "/pipeline/pos/").strip()
    if not next_path.startswith("/") or next_path.startswith("//"):
        next_path = "/pipeline/pos/"
    return redirect(BrovexErpBridge().build_sso_iframe_url(request.user, next_path))
