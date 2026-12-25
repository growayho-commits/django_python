from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from ..models import CoreCatalogProfile
from .workspace_portal_views import catalogue_workspace_view


@login_required
def catalogue_form_view(request, pk=None):
    """Dedicated Full-Page Catalogue Form view (mirrors party_form_view)."""
    item = None
    if pk is not None:
        qs = CoreCatalogProfile.objects.all()
        if not (request.user.is_superuser or request.user.is_staff):
            qs = qs.filter(owner=request.user)
        item = get_object_or_404(qs, pk=pk)

    if request.method == "POST":
        return catalogue_workspace_view(request)

    gst_val = ""
    if item is not None:
        try:
            gst_val = str(int(float(item.gst_percentage or 0)))
        except Exception:
            gst_val = "5"

    return render(
        request,
        "catalogs/catalogue_form.html",
        {
            "page_title": "Edit Catalogue" if item else "New Catalogue Item",
            "active_nav": "catalogues",
            "item": item,
            "item_gst_int": gst_val,
            "item_category_name": item.category.name if (item and getattr(item, "category", None)) else "",
            "item_barcode": getattr(item, "barcode_gtin", "") or "" if item else "",
            "item_hsn": (getattr(item, "hsn_sac_code", "") or getattr(item, "hsn_code", "") or "") if item else "",
            "item_mrp_price": (getattr(item, "mrp_price", None) or getattr(item, "mrp", None) or "") if item else "",
            "item_min_qty": (getattr(item, "min_order_quantity", None) or 1) if item else 1,
            "item_weight": (getattr(item, "weight_grams", None) or 500) if item else 500,
        },
    )
