import uuid
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from django.db import IntegrityError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from apps.catalogs.bundles_kits.models.bundle_kit_profile import BundleKitProfile
from apps.catalogs.categories.models.category_profile import CategoryProfile
from apps.catalogs.core_catalogs.forms.core_catalog_forms import CoreCatalogForm
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.core_catalogs.selectors.catalogue_portal_selectors import CataloguePortalSelector
from apps.catalogs.core_catalogs.selectors.core_catalog_selectors import CoreCatalogSelector
from apps.catalogs.core_catalogs.services.ai_catalogue_analyzer import analyze_catalogue_input
from apps.catalogs.core_catalogs.services.catalogue_portal_service import CataloguePortalService
from apps.catalogs.core_catalogs.services.delivery_coverage_service import CatalogueDeliveryCoverageService
from apps.catalogs.core_catalogs.services.india_locations import INDIA_STATE_DISTRICTS
from apps.catalogs.core_catalogs.services.pricing_calculator_service import CataloguePricingCalculatorService
from apps.common.location_service import LocationCoverageService
from apps.users.superusers.services.role_request_service import get_user_current_role

from .workspace_portal_views import _can_manage_commissions

@login_required
def manage_categories_view(request):
    can_manage = _can_manage_commissions(request.user) or ((get_user_current_role(request.user) or "").lower() in {"seller", "merchant", "superuser"})
    if not can_manage:
        messages.error(request, "Permission denied.")
        return redirect("catalogs:core_catalogs:catalogue_marketplace")

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_category":
            name = request.POST.get("name", "").strip()
            if name:
                try:
                    cat_obj = CataloguePortalService.create_unique_category(name, request.POST.get("description", "").strip())
                    parent_id = (request.POST.get("parent_id") or "").strip()
                    if parent_id.isdigit() and cat_obj is not None:
                        parent_obj = CategoryProfile.objects.filter(pk=int(parent_id)).first()
                        if parent_obj and parent_obj.pk != cat_obj.pk:
                            cat_obj.parent = parent_obj
                            cat_obj.save(update_fields=["parent"])
                    messages.success(request, f"Category '{name}' created.")
                except IntegrityError:
                    messages.error(request, f"Category '{name}' already exists.")
        elif action == "delete_category":
            cat = get_object_or_404(CategoryProfile, pk=request.POST.get("category_id"))
            cname = cat.name
            try:
                cat.delete()
                messages.success(request, f"Category '{cname}' deleted.")
            except Exception:
                cat.is_active = False
                cat.save(update_fields=["is_active"])
                messages.warning(request, f"Category '{cname}' is in use, so it was deactivated instead.")
        elif action == "toggle_category":
            cat = get_object_or_404(CategoryProfile, pk=request.POST.get("category_id"))
            cat.is_active = not cat.is_active
            cat.save(update_fields=["is_active"])
            messages.info(request, f"Category '{cat.name}' updated.")
        return redirect("catalogs:core_catalogs:manage_categories")

    return render(request, "catalogs/manage_categories.html", {"categories": CataloguePortalSelector.get_all_categories()})


@login_required
def manage_bundles_view(request):
    can_commission = _can_manage_commissions(request.user)
    current_role = "superuser" if request.user.is_superuser else (get_user_current_role(request.user) or "member").lower()
    if current_role not in {"seller", "merchant", "superuser"} and not can_commission:
        messages.error(request, "Permission denied.")
        return redirect("catalogs:core_catalogs:catalogue_marketplace")

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_bundle":
            bname = request.POST.get("bundle_name", "").strip()
            bsku = request.POST.get("bundle_sku", "").strip() or f"BND-{uuid.uuid4().hex[:6].upper()}"
            if bname:
                try:
                    CataloguePortalService.create_bundle(request.user, bname, bsku, request.POST.get("bundle_price"), request.POST.get("description", "").strip(), request.POST.getlist("catalogues"))
                    messages.success(request, f"Bundle '{bname}' created successfully.")
                except IntegrityError:
                    messages.error(request, "Bundle name or SKU already exists.")
        elif action == "toggle_bundle":
            bundle = get_object_or_404(BundleKitProfile, pk=request.POST.get("bundle_id"))
            if can_commission or bundle.owner_id == request.user.id:
                bundle.is_active = not bundle.is_active
                bundle.save(update_fields=["is_active"])
                messages.info(request, f"Bundle '{bundle.bundle_name}' status updated.")
        return redirect("catalogs:core_catalogs:manage_bundles")

    bundles, available_catalogues = CataloguePortalSelector.get_bundles_and_catalogues(request.user, can_commission)
    return render(request, "catalogs/manage_bundles.html", {"bundles": bundles, "available_catalogues": available_catalogues})


@login_required
def my_wishlist_view(request):
    items = CataloguePortalSelector.get_user_wishlist_items(request.user)
    wishlist_cards = [
        {"wishlist": item, "catalogue": item.catalogue, "pricing": CataloguePricingCalculatorService.calculate_price_breakdown(item.catalogue, quantity=item.catalogue.min_order_quantity or 1)}
        for item in items
    ]
    return render(request, "catalogs/my_wishlist.html", {"wishlist_cards": wishlist_cards})


@login_required
def configure_catalogue_pricing_view(request, pk):
    catalogue = get_object_or_404(CoreCatalogProfile, pk=pk)
    can_commission = _can_manage_commissions(request.user)
    is_owner = catalogue.owner_id == request.user.id
    if not (can_commission or is_owner):
        messages.error(request, "You do not have permission to configure pricing for this catalogue.")
        return redirect("catalogs:core_catalogs:catalogue_workspace")

    commission_cfg = CataloguePortalService.get_or_create_pricing_extra(catalogue)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "save_commissions" and can_commission:
            commission_cfg.configured_by = request.user
            commission_cfg.superuser_commission_mode = request.POST.get("superuser_commission_mode", "percentage")
            commission_cfg.superuser_commission_value = request.POST.get("superuser_commission_value") or 0
            commission_cfg.executive_commission_mode = request.POST.get("executive_commission_mode", "percentage")
            commission_cfg.executive_commission_value = request.POST.get("executive_commission_value") or 0
            commission_cfg.seller_commission_mode = request.POST.get("seller_commission_mode", "percentage")
            commission_cfg.seller_commission_value = request.POST.get("seller_commission_value") or 0
            commission_cfg.extra_handling_charge = request.POST.get("extra_handling_charge") or 0
            commission_cfg.estimated_delivery_charge = request.POST.get("estimated_delivery_charge") or 0
            commission_cfg.save()
            messages.success(request, f"Commission & pricing rules updated for '{catalogue.name}'.")
        elif action == "add_bulk_tier" and (is_owner or can_commission):
            CataloguePortalService.create_pricing_tier(
                catalogue,
                request.POST.get("tier_name", "Bulk Tier").strip(),
                request.POST.get("min_quantity"),
                request.POST.get("max_quantity"),
                request.POST.get("adjustment_type", "fixed_price"),
                request.POST.get("tier_value"),
            )
            messages.success(request, f"Bulk quantity tier added to '{catalogue.name}'.")
        return redirect("catalogs:core_catalogs:configure_catalogue_pricing", pk=catalogue.pk)

    return render(request, "catalogs/configure_catalogue_pricing.html", {
        "catalogue": catalogue,
        "can_commission": can_commission,
        "commission_cfg": commission_cfg,
        "tiers": catalogue.pricing_tiers.all().order_by("min_quantity"),
        "sample_breakdown": CataloguePricingCalculatorService.calculate_price_breakdown(catalogue, quantity=catalogue.min_order_quantity or 1),
    })


@login_required
def approve_catalogue_view(request, pk):
    if not _can_manage_commissions(request.user):
        messages.error(request, "Only Superuser or Catalogs Executive can approve catalogues.")
        return redirect("catalogs:core_catalogs:catalogue_workspace")
    catalogue = get_object_or_404(CoreCatalogProfile, pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("approval_status", "approved")
        if new_status in {"approved", "rejected", "pending"}:
            catalogue.approval_status = new_status
            catalogue.save(update_fields=["approval_status", "updated_at"])
            if new_status == "approved":
                cfg = CataloguePortalService.get_or_create_pricing_extra(catalogue)
                override_comm = (request.POST.get("superuser_commission_value") or "").strip()
                if override_comm != "":
                    try:
                        cfg.configured_by = request.user
                        cfg.superuser_commission_mode = "percentage"
                        cfg.superuser_commission_value = max(0.0, float(override_comm))
                        cfg.save(update_fields=["configured_by", "superuser_commission_mode", "superuser_commission_value"])
                    except Exception:
                        pass
                elif not cfg.superuser_commission_value and not cfg.executive_commission_value and not cfg.seller_commission_value:
                    cfg.configured_by = request.user
                    cfg.superuser_commission_mode = "percentage"
                    cfg.superuser_commission_value = 5.00
                    cfg.save(update_fields=["configured_by", "superuser_commission_mode", "superuser_commission_value"])
                if "transport_included" in request.POST:
                    catalogue.transport_included = request.POST.get("transport_included") in {"1", "true", "on", "yes"}
                    catalogue.save(update_fields=["transport_included", "updated_at"])
            messages.success(request, f"Catalogue '{catalogue.name}' marked as {new_status.upper()}.")
    return redirect("catalogs:core_catalogs:catalogue_workspace")
