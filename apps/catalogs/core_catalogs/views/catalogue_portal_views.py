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


def _can_manage_commissions(user):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    role = (get_user_current_role(user) or "").lower()
    if role == "superuser":
        return True
    if role == "executive":
        return CataloguePortalSelector.is_catalogs_executive(user)
    return False


@login_required
def catalogue_workspace_view(request):
    current_role = (get_user_current_role(request.user) or "member").lower()
    if request.user.is_superuser:
        current_role = "superuser"

    can_commission = _can_manage_commissions(request.user)
    can_create = current_role in {"seller", "merchant", "superuser"} or can_commission
    merchant_owners, seller_owners = CataloguePortalSelector.get_merchant_and_seller_owners() if can_commission else ([], [])

    if request.method == "POST" and can_create:
        form = CoreCatalogForm(request.POST)
        if form.is_valid():
            catalogue = form.save(commit=False)
            CataloguePortalService.assign_catalogue_owner_and_channel(
                catalogue, request.user, request.POST.get("owner_id", "").strip(), can_commission
            )
            raw_locations = request.POST.get("delivery_locations_text", "")
            catalogue.delivery_locations = [loc.strip() for loc in raw_locations.split(",") if loc.strip()]
            catalogue.approval_status = "approved" if request.user.is_superuser else "pending"
            catalogue.save()
            CataloguePortalService.save_inline_catalogue_extras(
                catalogue=catalogue,
                request_user=request.user,
                files=request.FILES.getlist("media_files"),
                media_urls_text=request.POST.get("media_urls_text", ""),
                spec_groups=request.POST.getlist("spec_group[]"),
                spec_keys=request.POST.getlist("spec_key[]"),
                spec_values=request.POST.getlist("spec_value[]"),
                initial_stock=request.POST.get("initial_stock", 0),
            )
            messages.success(request, f"Catalogue '{catalogue.name}' saved successfully.")
            return redirect("catalogs:core_catalogs:catalogue_workspace")
    else:
        form = CoreCatalogForm()

    catalogues = CoreCatalogSelector.get_all_catalogues() if can_commission else CoreCatalogSelector.get_owner_catalogues(request.user)
    return render(request, "catalogs/catalogue_workspace.html", {
        "current_role": current_role,
        "can_create": can_create,
        "can_commission": can_commission,
        "merchant_owners": merchant_owners,
        "seller_owners": seller_owners,
        "india_locations": INDIA_STATE_DISTRICTS,
        "form": form,
        "catalogues": catalogues,
    })


@login_required
def manage_catalogue_details_view(request, pk):
    catalogue = get_object_or_404(CoreCatalogProfile, pk=pk)
    can_commission = _can_manage_commissions(request.user)
    if not (can_commission or catalogue.owner_id == request.user.id):
        messages.error(request, "You do not have permission to edit details for this catalogue.")
        return redirect("catalogs:core_catalogs:catalogue_workspace")

    inventory = CataloguePortalService.get_or_create_inventory(catalogue, request.user)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "save_inventory":
            inventory.stock_quantity = max(0, int(request.POST.get("stock_quantity") or 0))
            inventory.reserved_quantity = max(0, int(request.POST.get("reserved_quantity") or 0))
            inventory.low_stock_threshold = max(0, int(request.POST.get("low_stock_threshold") or 5))
            inventory.warehouse_location = request.POST.get("warehouse_location", "").strip()
            inventory.save()
            messages.success(request, f"Inventory updated for '{catalogue.name}'.")
        elif action == "add_variant":
            vname = request.POST.get("variant_name", "").strip()
            vsku = request.POST.get("variant_sku", "").strip() or f"{catalogue.sku}-{uuid.uuid4().hex[:4].upper()}"
            if vname:
                try:
                    CataloguePortalService.add_variant(catalogue, vname, vsku, request.POST.get("price_adjustment"), request.POST.get("variant_stock"))
                    messages.success(request, f"Variant '{vname}' added.")
                except IntegrityError:
                    messages.error(request, f"Variant SKU '{vsku}' already exists.")
        elif action == "delete_variant":
            CataloguePortalService.delete_variant(catalogue, request.POST.get("item_id"))
            messages.info(request, "Variant removed.")
        elif action == "add_media":
            murl = request.POST.get("media_url", "").strip()
            if murl:
                CataloguePortalService.add_media(catalogue, request.POST.get("media_type", "image"), murl, request.POST.get("alt_text", "").strip(), bool(request.POST.get("is_primary")), request.POST.get("display_order"))
                messages.success(request, "Media item added.")
        elif action == "delete_media":
            CataloguePortalService.delete_media(catalogue, request.POST.get("item_id"))
            messages.info(request, "Media item removed.")
        elif action == "add_specification":
            skey, sval = request.POST.get("spec_key", "").strip(), request.POST.get("spec_value", "").strip()
            if skey and sval:
                CataloguePortalService.add_specification(catalogue, request.POST.get("spec_group", "General").strip(), skey, sval, request.POST.get("display_order"))
                messages.success(request, f"Specification '{skey}' added.")
        elif action == "delete_specification":
            CataloguePortalService.delete_specification(catalogue, request.POST.get("item_id"))
            messages.info(request, "Specification removed.")
        return redirect("catalogs:core_catalogs:manage_catalogue_details", pk=catalogue.pk)

    return render(request, "catalogs/manage_catalogue_details.html", {
        "catalogue": catalogue,
        "inventory": inventory,
        "variants": catalogue.variants.all().order_by("variant_name"),
        "medias": catalogue.medias.all().order_by("display_order", "-is_primary"),
        "specifications": catalogue.specifications.all().order_by("display_order", "spec_group"),
    })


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
                    CataloguePortalService.create_unique_category(name, request.POST.get("description", "").strip())
                    messages.success(request, f"Category '{name}' created.")
                except IntegrityError:
                    messages.error(request, f"Category '{name}' already exists.")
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
            messages.success(request, f"Catalogue '{catalogue.name}' marked as {new_status.upper()}.")
    return redirect("catalogs:core_catalogs:catalogue_workspace")


@login_required
def catalogue_marketplace_view(request):
    current_role = "superuser" if request.user.is_superuser else (get_user_current_role(request.user) or "member").lower()
    if current_role in ("member", "executive"):
        trade_channel = "b2c"
    else:
        default_channel = "b2b" if current_role == "seller" else "all"
        trade_channel = request.GET.get("channel", default_channel).strip().lower()

    category_id = request.GET.get("category") or None
    search_query = request.GET.get("q", "").strip()
    pincode = request.GET.get("pincode", "").strip() or None
    taluk = request.GET.get("taluk", "").strip() or None
    district = request.GET.get("district", "").strip() or None
    state = request.GET.get("state", "").strip() or None

    active_address_label = ""
    if current_role == "member" and not any([pincode, taluk, district, state]):
        addr = CataloguePortalSelector.get_member_default_address(request.user)
        if addr:
            pincode, district, state = addr.pincode or None, addr.city or None, addr.state or None
            active_address_label = f"{addr.city} - {addr.pincode}" if addr.pincode else addr.city

    if not any([pincode, taluk, district, state]):
        cookie_pin = (request.COOKIES.get("hm_pincode") or "").strip()
        if cookie_pin.isdigit() and len(cookie_pin) == 6:
            pincode = cookie_pin
            active_address_label = f"Pincode {cookie_pin}"

    all_matching_qs = CoreCatalogSelector.get_approved_marketplace_catalogues(
        category_id=category_id, search_query=search_query, trade_channel=trade_channel if trade_channel in {"b2b", "b2c"} else None
    )
    if request.user.is_authenticated and not request.user.is_superuser:
        all_matching_qs = all_matching_qs.exclude(owner=request.user)

    assigned_owner_ids = set()
    if current_role == "member":
        mp = getattr(request.user, "member_profile", None)
        if mp and getattr(mp, "assigned_seller", None) and mp.assigned_seller.user_id:
            assigned_owner_ids.add(mp.assigned_seller.user_id)
    elif current_role == "executive":
        assigned_owner_ids.update(CataloguePortalSelector.get_executive_assigned_seller_ids(request.user))

    wishlisted_ids = CataloguePortalSelector.get_user_wishlisted_ids(request.user)
    has_loc = any([pincode, taluk, district, state])
    tier1_assigned, tier2_local, tier3_explore = [], [], []

    for cat in all_matching_qs.order_by("-id"):
        supplier_role = get_user_current_role(cat.owner).title() if cat.owner else "Platform"
        is_assigned = cat.owner_id in assigned_owner_ids
        is_local = True if not has_loc else CatalogueDeliveryCoverageService.is_deliverable_to(cat, pincode=pincode, taluk=taluk, district=district, state=state)
        mrp = float(cat.mrp_price or 0)
        pricing = CataloguePricingCalculatorService.calculate_price_breakdown(cat, quantity=cat.min_order_quantity or 1)
        final_p = float(pricing.get("final_total") or 0)
        discount_pct = int(round(((mrp - final_p) / mrp) * 100)) if mrp > final_p > 0 else 0
        avg_r, rev_cnt = CataloguePortalSelector.get_catalogue_review_stats(cat)
        card = {
            "catalogue": cat, "supplier_role": supplier_role, "is_assigned": is_assigned, "is_local": is_local,
            "is_wishlisted": cat.id in wishlisted_ids, "pricing": pricing, "discount_pct": discount_pct,
            "avg_rating": avg_r, "review_count": rev_cnt,
        }
        if is_assigned and is_local:
            tier1_assigned.append(card)
        elif is_local:
            tier2_local.append(card)
        else:
            tier3_explore.append(card)

    active_campaigns, active_coupons = CataloguePortalSelector.get_active_campaigns_and_coupons()
    session_cart = request.session.get("hm_cart", {})
    cart_count = sum(item.get("quantity", 0) for item in session_cart.values())

    return render(request, "catalogs/catalogue_marketplace.html", {
        "current_role": current_role,
        "catalogue_cards": tier1_assigned + tier2_local + tier3_explore,
        "tier1_assigned": tier1_assigned,
        "tier2_local": tier2_local,
        "tier3_explore": tier3_explore,
        "categories": CataloguePortalSelector.get_active_categories(50),
        "quick_categories": CataloguePortalSelector.get_quick_categories(12),
        "active_campaigns": active_campaigns,
        "active_coupons": active_coupons,
        "cart_count": cart_count,
        "wishlisted_count": len(wishlisted_ids),
        "active_address_label": active_address_label,
        "filter_open": any([request.GET.get("category"), request.GET.get("pincode"), request.GET.get("taluk"), request.GET.get("district"), request.GET.get("state")]),
        "filters": {"channel": trade_channel, "category": category_id, "q": search_query, "pincode": pincode or "", "taluk": taluk or "", "district": district or "", "state": state or ""},
    })


def catalogue_detail_view(request, pk):
    catalogue = get_object_or_404(CoreCatalogProfile, pk=pk)
    is_auth = request.user.is_authenticated
    if catalogue.approval_status != "approved" and (not is_auth or (catalogue.owner_id != request.user.id and not _can_manage_commissions(request.user))):
        messages.error(request, "This catalogue is not yet approved for marketplace viewing.")
        return redirect("catalogs:core_catalogs:catalogue_marketplace" if is_auth else "/")

    min_qty = catalogue.min_order_quantity or 1
    try:
        selected_qty = max(min_qty, int(request.GET.get("qty", min_qty) or min_qty))
    except ValueError:
        selected_qty = min_qty

    check_pincode = request.GET.get("check_pincode", "").strip() or None
    check_taluk = request.GET.get("check_taluk", "").strip() or None
    check_district = request.GET.get("check_district", "").strip() or None
    check_state = request.GET.get("check_state", "").strip() or None
    delivery_checked = any([check_pincode, check_taluk, check_district, check_state])
    is_deliverable = LocationCoverageService.is_location_covered(
        scope=catalogue.delivery_scope, locations=catalogue.delivery_locations,
        pincode=check_pincode, taluk=check_taluk, district=check_district, state=check_state,
    ) if delivery_checked else None

    avg_rating, review_count = CataloguePortalSelector.get_catalogue_review_stats(catalogue)
    return render(request, "catalogs/catalogue_detail.html", {
        "catalogue": catalogue,
        "supplier_role": get_user_current_role(catalogue.owner).title() if catalogue.owner else "Platform",
        "selected_qty": selected_qty,
        "breakdown": CataloguePricingCalculatorService.calculate_price_breakdown(catalogue, quantity=selected_qty),
        "tiers": list(catalogue.pricing_tiers.all().order_by("min_quantity")),
        "variants": CataloguePortalSelector.get_related_records(catalogue, "variant"),
        "medias": CataloguePortalSelector.get_related_records(catalogue, "media"),
        "specifications": CataloguePortalSelector.get_related_records(catalogue, "specification"),
        "inventories": CataloguePortalSelector.get_related_records(catalogue, "inventory"),
        "reviews": CataloguePortalSelector.get_approved_reviews(catalogue),
        "avg_rating": avg_rating,
        "review_count": review_count,
        "is_wishlisted": CataloguePortalSelector.is_wishlisted(request.user, catalogue),
        "delivery_checked": delivery_checked,
        "is_deliverable": is_deliverable,
        "check_location": {"pincode": check_pincode or "", "taluk": check_taluk or "", "district": check_district or "", "state": check_state or ""},
    })


@login_required
def toggle_wishlist_view(request, pk):
    catalogue = get_object_or_404(CoreCatalogProfile, pk=pk)
    if request.method == "POST":
        added = CataloguePortalService.toggle_wishlist(request.user, catalogue)
        if added:
            messages.success(request, f"Added '{catalogue.name}' to your wishlist.")
        else:
            messages.info(request, f"Removed '{catalogue.name}' from your wishlist.")
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER")
    return redirect(next_url) if next_url else redirect("catalogs:core_catalogs:catalogue_detail", pk=catalogue.pk)


@login_required
def submit_catalogue_review_view(request, pk):
    catalogue = get_object_or_404(CoreCatalogProfile, pk=pk)
    if request.method == "POST":
        try:
            score = int(request.POST.get("rating_score", 5))
        except ValueError:
            score = 5
        CataloguePortalService.submit_review(request.user, catalogue, score, request.POST.get("comment", "").strip())
        messages.success(request, f"Thank you! Your {max(1, min(5, score))}-star review for '{catalogue.name}' has been posted.")
    return redirect("catalogs:core_catalogs:catalogue_detail", pk=catalogue.pk)


@login_required
def add_to_cart_session_view(request, pk):
    catalogue = get_object_or_404(CoreCatalogProfile, pk=pk, approval_status="approved")
    if request.method == "POST":
        raw_qty = request.POST.get("qty") or request.POST.get("quantity")
        qty = CataloguePortalService.add_to_session_cart(request, catalogue, raw_qty, request.POST.get("variant_label", "").strip())
        messages.success(request, f"Added {qty} x '{catalogue.name}' to your cart.")
        if request.POST.get("buy_now") == "1":
            return redirect("marketing_leads:checkout_flows:checkout_portal")
    return redirect("catalogs:core_catalogs:catalogue_detail", pk=catalogue.pk)


def category_autocomplete_api(request):
    return JsonResponse({"results": CataloguePortalSelector.search_active_categories(request.GET.get("q", "").strip())})


@login_required
def ai_analyze_catalogue_api(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    hint_name = request.POST.get("hint_name", "").strip()
    uploaded = request.FILES.get("image")
    img_bytes, mime_type, fname, uploaded_url = None, "image/jpeg", "", ""
    if uploaded:
        fname = uploaded.name
        mime_type = getattr(uploaded, "content_type", "image/jpeg") or "image/jpeg"
        img_bytes = uploaded.read()
        uploaded.seek(0)
        saved_path = default_storage.save(f"catalogues/ai_uploads/{uuid.uuid4().hex[:8]}_{fname}", uploaded)
        uploaded_url = default_storage.url(saved_path)
    result = analyze_catalogue_input(image_bytes=img_bytes, mime_type=mime_type, filename=fname, hint_name=hint_name)
    result["uploaded_image_url"] = uploaded_url
    return JsonResponse(result)
