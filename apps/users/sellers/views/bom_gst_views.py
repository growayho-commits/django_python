from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.users.sellers.models.seller_addons import ManufacturingBOM, ProductionBatch
from apps.users.sellers.services.bom_gst_service import BOMGSTService


@login_required
def bom_gst_view(request):
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "create_bom":
            cat_id = request.POST.get("finished_catalogue_id")
            bom_name = request.POST.get("bom_name", "").strip()
            raw_text = request.POST.get("raw_materials_text", "").strip()
            cost = Decimal(str(request.POST.get("estimated_unit_cost") or "0"))
            if cat_id and bom_name:
                raw_list = [x.strip() for x in raw_text.splitlines() if x.strip()]
                ManufacturingBOM.objects.create(
                    seller=request.user,
                    finished_catalogue_id=cat_id,
                    bom_name=bom_name,
                    raw_materials=raw_list,
                    estimated_unit_cost=cost,
                )
                messages.success(request, f"BOM '{bom_name}' created.")
            return redirect("sellers:bom_gst")

        if action == "record_batch":
            try:
                batch = BOMGSTService.record_production_batch(
                    seller=request.user,
                    bom_id=request.POST.get("bom_id"),
                    batch_code=request.POST.get("batch_code", ""),
                    produced_qty=request.POST.get("produced_qty") or 1,
                    expiry_date=request.POST.get("expiry_date") or None,
                    notes=request.POST.get("notes", ""),
                )
                messages.success(request, f"Batch {batch.batch_code} (+{batch.produced_qty}) added to online stock!")
            except Exception as exc:
                messages.error(request, str(exc))
            return redirect("sellers:bom_gst")

    gst_summary = BOMGSTService.build_gst_summary(request.user)
    catalogues = CoreCatalogProfile.objects.filter(owner=request.user).order_by("name")
    boms = ManufacturingBOM.objects.filter(seller=request.user).select_related("finished_catalogue")
    batches = ProductionBatch.objects.filter(seller=request.user).select_related("bom", "bom__finished_catalogue")[:15]
    return render(request, "sellers/bom_gst.html", {
        "gst_summary": gst_summary,
        "catalogues": catalogues,
        "boms": boms,
        "batches": batches,
    })


@login_required
def export_gstr1_json_view(request):
    summary = BOMGSTService.build_gst_summary(request.user)
    resp = JsonResponse(summary["gstr1_payload"], json_dumps_params={"indent": 2})
    resp["Content-Disposition"] = 'attachment; filename="gronexo_gstr1_export.json"'
    return resp
