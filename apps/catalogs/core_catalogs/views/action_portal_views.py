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
