from django.http import Http404
from django.shortcuts import get_object_or_404, render
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.users.sellers.models.seller_profile import SellerProfile

RESERVED_SLUGS = {"admin", "api", "static", "media", "robots.txt", "sitemap.xml", "login", "register", "logout", "portal", "brovex", "groway"}
def seller_mini_storefront_view(request, store_slug):
    if store_slug.lower() in RESERVED_SLUGS:
        raise Http404("Reserved route")
    seller_prof = get_object_or_404(SellerProfile.objects.select_related("user"), store_slug__iexact=store_slug)
    q = (request.GET.get("q") or "").strip()
    cats = CoreCatalogProfile.objects.filter(owner=seller_prof.user, is_active=True, approval_status="approved").exclude(listing_mode="pos_only").prefetch_related("medias", "inventory")
    if q: cats = cats.filter(name__icontains=q)
    return render(request, "sellers/mini_storefront.html", {"seller_prof": seller_prof, "catalogues": cats[:60], "q": q})
