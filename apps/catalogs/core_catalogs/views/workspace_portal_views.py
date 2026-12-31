from apps.users.sellers.models.seller_addons import POSBill
from apps.users.sellers.services.pos_khata_service import POSKhataService
import json
from apps.catalogs.core_catalogs.services.delivery_coverage_service import enforce_intra_state_scope_for_seller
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
import uuid
from decimal import Decimal
from apps.catalogs.variants.models.variant_profile import CatalogVariantProfile
from apps.catalogs.core_catalogs.selectors.catalogue_portal_selectors import CataloguePortalSelector
from apps.catalogs.core_catalogs.selectors.core_catalog_selectors import CoreCatalogSelector
from apps.systems.services.catalogue_ai_intelligence import compute_listing_health_score
from apps.catalogs.core_catalogs.services.ai_catalogue_analyzer import analyze_catalogue_input
from apps.catalogs.core_catalogs.services.catalogue_onboarding_service import clone_existing_catalogue
from apps.catalogs.core_catalogs.services.catalogue_portal_service import CataloguePortalService
from apps.catalogs.core_catalogs.services.gs1_barcode import validate_gs1_gtin
from apps.catalogs.core_catalogs.services.delivery_coverage_service import CatalogueDeliveryCoverageService
from apps.catalogs.core_catalogs.services.india_locations import INDIA_STATE_DISTRICTS
from apps.catalogs.core_catalogs.services.pricing_calculator_service import CataloguePricingCalculatorService
from apps.common.location_service import LocationCoverageService
from apps.common.services.approval_workflow_service import ApprovalWorkflowService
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


def _missing_marketplace_fields(catalogue, files=None, media_urls_text=""):
    missing = []
    if not (getattr(catalogue, "brand", "") or "").strip():
        missing.append("Brand")
    if not getattr(catalogue, "category_id", None):
        missing.append("Category")
    if not ((getattr(catalogue, "hsn_sac_code", "") or getattr(catalogue, "hsn_code", "") or "").strip()):
        missing.append("HSN Code")
    if not getattr(catalogue, "mrp_price", None) or catalogue.mrp_price <= 0:
        missing.append("MRP Price")
    if not ((getattr(catalogue, "description", "") or "").strip() or getattr(catalogue, "key_features", None)):
        missing.append("Description / Key Features")
    if not getattr(catalogue, "weight_grams", None) or catalogue.weight_grams <= 0:
        missing.append("Weight (grams)")
    has_existing_media = False
    if getattr(catalogue, "pk", None):
        try:
            from apps.catalogs.catalog_medias.models import CatalogMediaProfile
            has_existing_media = CatalogMediaProfile.objects.filter(catalogue_id=catalogue.pk).exists()
        except Exception:
            has_existing_media = False
    has_new_media = bool(files) or bool((media_urls_text or "").strip())
    if not (has_existing_media or has_new_media):
        missing.append("At least 1 Product Photo / Media URL")
    return missing

@login_required


def _sync_brx_professional_service(catalogue, request):
    """Auto-create or update linked ProfessionalProfile (SAC) when Service & Warranty is enabled on a Product."""
    if not (
        request.POST.get("svc_create_listing") == "1"
        or getattr(catalogue, "requires_installation_service", False)
        or getattr(catalogue, "amc_eligible", False)
    ):
        return
    sac = (request.POST.get("service_sac_code") or getattr(catalogue, "service_sac_code", "") or "").strip()
    if not (sac or request.POST.get("svc_starting_fee") or getattr(catalogue, "requires_installation_service", False) or getattr(catalogue, "amc_eligible", False)):
        return
    from decimal import Decimal, InvalidOperation
    from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile, ProfessionalMedia

    def _d(k, default="0.00"):
        raw = (request.POST.get(k) or "").strip()
        if raw == "":
            return Decimal(default) if default is not None else None
        try:
            return max(Decimal("0.00"), Decimal(raw))
        except InvalidOperation:
            return Decimal(default) if default is not None else None

    owner = catalogue.owner or request.user
    skill_title = (catalogue.name or "Service")[:180]
    svc_cat_label = (getattr(catalogue, "service_category", "") or "Installation / Repair").strip()
    desc = (catalogue.description or f"{svc_cat_label} service for {catalogue.name}").strip()

    defaults = {
        "hsn_service_code": sac or "998719",
        "description": desc,
        "starting_fee": _d("svc_starting_fee", "0.00"),
        "price_unit": (request.POST.get("svc_price_unit") or "per_visit").strip()[:40],
        "get_best_quote": request.POST.get("svc_get_best_quote") == "1",
        "gst_percentage": _d("svc_gst_percentage", "18.00"),
        "is_tax_inclusive": request.POST.get("svc_is_tax_inclusive") == "1",
        "visiting_charge": _d("svc_visiting_charge", None),
        "service_mode": (request.POST.get("svc_service_mode") or "on_site").strip()[:40],
        "delivery_scope": (request.POST.get("svc_delivery_scope") or "district").strip()[:40],
        "city": (request.POST.get("svc_city") or "").strip()[:100],
        "pincode": (request.POST.get("svc_pincode") or "").strip()[:20],
        "turnaround_time": (request.POST.get("svc_turnaround_time") or "").strip()[:100],
        "working_hours": (request.POST.get("svc_working_hours") or "").strip()[:100],
        "whats_included": (request.POST.get("svc_whats_included") or "").strip(),
        "whats_excluded": (request.POST.get("svc_whats_excluded") or "").strip(),
        "service_warranty": (getattr(catalogue, "warranty_summary", "") or "").strip()[:200],
        "demo_video_url": (request.POST.get("svc_demo_video_url") or "").strip()[:200],
        "experience_years": 0,
        "approval_status": "approved" if request.user.is_superuser else "pending",
    }
    try:
        prof, _created = ProfessionalProfile.objects.update_or_create(
            user=owner,
            skill_title=skill_title,
            defaults=defaults,
        )
        for gf in request.FILES.getlist("svc_gallery_files"):
            ProfessionalMedia.objects.create(
                profile=prof,
                media_type="image",
                file=gf,
                caption=skill_title[:200],
            )
    except Exception as exc:
        print("WARN _sync_brx_professional_service:", exc)



def _normalize_cat_post(post_data):
    """Ensure legacy/cached form values & blank defaults match CoreCatalogProfile choices."""
    d = post_data.copy()
    u = (d.get("unit") or "").strip().lower()
    unit_map = {"pcs": "pc", "piece": "pc", "pieces": "pc", "nos": "pc", "no": "pc", "l": "ltr", "litre": "ltr", "liter": "ltr", "kgs": "kg", "boxes": "box", "sets": "set"}
    if u in unit_map:
        d["unit"] = unit_map[u]
    elif not u:
        d["unit"] = "pc"
    ds = (d.get("delivery_scope") or "").strip().lower()
    ds_map = {"pan_india": "all_india", "pan-india": "all_india", "local": "pincode", "india": "all_india"}
    if ds in ds_map:
        d["delivery_scope"] = ds_map[ds]
    elif not ds:
        d["delivery_scope"] = "all_india"
    if not (d.get("weight_grams") or "").strip():
        d["weight_grams"] = "500"
    if not (d.get("moq") or "").strip():
        d["moq"] = "1"
    return d


def _save_brx_commission_pricing(catalogue, request):
    if not _can_manage_commissions(request.user):
        return
    if not getattr(catalogue, 'pk', None):
        return
    from decimal import Decimal, InvalidOperation
    from apps.catalogs.pricing_extras.models.pricing_extra_profile import PricingExtraProfile

    def _dec(k):
        raw = (request.POST.get(k) or "").strip()
        if raw == "":
            return Decimal("0.00")
        try:
            return max(Decimal("0.00"), Decimal(raw))
        except InvalidOperation:
            return Decimal("0.00")

    def _mode(k):
        m = (request.POST.get(k) or "percentage").strip().lower()
        return m if m in {"percentage", "fixed"} else "percentage"

    keys = [
        "superuser_commission_value", "executive_commission_value",
        "seller_commission_value", "extra_handling_charge", "estimated_delivery_charge",
    ]
    if any(k in request.POST for k in keys):
        PricingExtraProfile.objects.update_or_create(
            catalogue=catalogue,
            defaults={
                "configured_by": request.user,
                "superuser_commission_mode": _mode("superuser_commission_mode"),
                "superuser_commission_value": _dec("superuser_commission_value"),
                "executive_commission_mode": _mode("executive_commission_mode"),
                "executive_commission_value": _dec("executive_commission_value"),
                "seller_commission_mode": _mode("seller_commission_mode"),
                "seller_commission_value": _dec("seller_commission_value"),
                "extra_handling_charge": _dec("extra_handling_charge"),
                "estimated_delivery_charge": _dec("estimated_delivery_charge"),
                "is_active": True,
            },
        )


def catalogue_workspace_view(request, full_page_new=False):
    current_role = (get_user_current_role(request.user) or "member").lower()
    if request.user.is_superuser:
        current_role = "superuser"

    can_commission = _can_manage_commissions(request.user)
    can_create = current_role in {"seller", "merchant", "superuser"} or can_commission
    merchant_owners, seller_owners = CataloguePortalSelector.get_merchant_and_seller_owners() if can_commission else ([], [])

    if request.method == "POST" and can_create:
        post_action = request.POST.get("action")
        if post_action == "delete_catalogue":
            cat = get_object_or_404(CoreCatalogProfile, pk=request.POST.get("target_id"))
            if can_commission or cat.owner_id == request.user.id:
                cat_name = cat.name
                try:
                    cat.delete()
                    messages.success(request, f"Catalogue '{cat_name}' deleted.")
                except Exception:
                    cat.is_active = False
                    cat.save(update_fields=["is_active"])
                    messages.warning(request, f"Catalogue '{cat_name}' is linked to orders/bills, so it was archived instead.")
            else:
                messages.error(request, "You do not have permission to delete this catalogue.")
            return redirect("catalogs:core_catalogs:catalogue_workspace")

        if post_action == "submit_catalogue_approval":
            cat = get_object_or_404(CoreCatalogProfile, pk=request.POST.get("target_id"))
            if can_commission or cat.owner_id == request.user.id:
                ApprovalWorkflowService.submit_for_approval(cat)
                messages.success(request, f"Catalogue '{cat.name}' submitted for approval.")
            return redirect("catalogs:core_catalogs:catalogue_workspace")

        if post_action == "catalogue_thread_reply":
            cat = get_object_or_404(CoreCatalogProfile, pk=request.POST.get("target_id"))
            if can_commission or cat.owner_id == request.user.id:
                msg_text = request.POST.get("message", "").strip()
                attachment = request.FILES.get("attachment")
                if msg_text or attachment:
                    mark_rec = can_commission and (request.POST.get("mark_reconsider") == "1")
                    ApprovalWorkflowService.add_message(cat, request.user, msg_text, attachment, mark_reconsider=mark_rec)
                    messages.success(request, "Clarification comment sent.")
                else:
                    messages.error(request, "Please enter a comment or attach a file.")
            return redirect("catalogs:core_catalogs:catalogue_workspace")

        if post_action == "create_pos_bill":
            is_ajax = request.headers.get("X-Requested-With") == "XMLHttpRequest"
            try:
                seller_upi = request.POST.get("seller_upi_id", "").strip()
                sp = getattr(request.user, "seller_profile", None)
                if sp and seller_upi and seller_upi != sp.upi_id:
                    sp.upi_id = seller_upi
                    sp.save(update_fields=["upi_id", "updated_at"])
                items_data = json.loads(request.POST.get("pos_items_json") or "[]")
                bill = POSKhataService.create_pos_bill(
                    seller=request.user,
                    customer_name=request.POST.get("customer_name", "").strip(),
                    customer_phone=request.POST.get("customer_phone", "").strip(),
                    payment_mode=request.POST.get("payment_mode", "cash"),
                    items_data=items_data,
                    discount_amount=request.POST.get("discount_amount") or "0",
                    paid_amount=request.POST.get("paid_amount", "").strip(),
                    member_user_id=request.POST.get("member_user_id") or None,
                    apply_upi_discount=(request.POST.get("apply_upi_discount") == "1"),
                )
                if is_ajax:
                    return JsonResponse({"ok": True, "bill_number": bill.bill_number, "total_amount": str(bill.total_amount)})
                messages.success(request, f"POS Bill {bill.bill_number} generated (Total Rs.{bill.total_amount}). Stock synced!")
            except Exception as exc:
                if is_ajax:
                    return JsonResponse({"ok": False, "error": str(exc)}, status=400)
                messages.error(request, str(exc))
            return redirect("catalogs:core_catalogs:catalogue_workspace")

        if post_action == "clone_existing":
            raw_locs = request.POST.get("delivery_locations_text", "")
            locs = [loc.strip() for loc in raw_locs.split(",") if loc.strip()]
            cloned = clone_existing_catalogue(
                source_id=request.POST.get("source_catalogue_id"),
                request_user=request.user,
                selected_owner_id=request.POST.get("owner_id", "").strip(),
                can_commission=can_commission,
                base_price=request.POST.get("clone_base_price") or None,
                mrp_price=request.POST.get("clone_mrp_price") or None,
                stock_qty=int(request.POST.get("clone_stock") or 20),
                delivery_scope=enforce_intra_state_scope_for_seller(request.user, request.POST.get("clone_delivery_scope", ""))[0],
                delivery_locations=locs,
            )
            messages.success(request, f"Mapped '{cloned.name}' ({cloned.sku}) to your workspace!")
            return redirect("catalogs:core_catalogs:catalogue_workspace")

        edit_cat_id = (request.POST.get("edit_catalogue_id") or "").strip()
        edit_instance = None
        if edit_cat_id.isdigit():
            qs_edit = CoreCatalogProfile.objects.filter(pk=int(edit_cat_id))
            if not (can_commission or request.user.is_superuser):
                qs_edit = qs_edit.filter(owner=request.user)
            edit_instance = qs_edit.first()
        # GS1 vs Internal/Manufacturer Code Separation (never block local/custom barcodes)
        post_data = _normalize_cat_post(request.POST)
        raw_gtin = (post_data.get("barcode_gtin") or "").strip()
        if raw_gtin:
            gs1_ok, gs1_code, gs1_msg = validate_gs1_gtin(raw_gtin)
            if not gs1_ok:
                post_data["barcode_gtin"] = ""
                if not (post_data.get("sku") or "").strip():
                    post_data["sku"] = raw_gtin[:80]
                messages.info(
                    request,
                    f"'{raw_gtin}' is not a standard GS1 GTIN — saved as Manufacturer / Internal Code (SKU) instead so global GS1 data stays clean."
                )
        _defaults = {
            "delivery_scope": "all_india",
            "trade_channel": "both",
            "approval_status": "approved" if (post_data.get("listing_mode") or "pos_only") == "pos_only" else "pending",
            "length_cm": "10",
            "width_cm": "10",
            "height_cm": "10",
            "master_carton_qty": "1",
            "subscription_discount_pct": "0.00",
            "lead_time_days": "2",
            "unit": "unit",
            "is_active": "on",
        }
        for _fname, _dval in _defaults.items():
            if not (post_data.get(_fname) or "").strip():
                try:
                    _fld = CoreCatalogProfile._meta.get_field(_fname)
                    _choices = [c[0] for c in (_fld.choices or [])]
                    if _choices and _dval not in _choices:
                        _dval = _choices[0]
                    elif getattr(_fld, "default", None) not in (None, ""):
                        _dval = str(_fld.default) if not callable(_fld.default) else _dval
                except Exception:
                    pass
                post_data[_fname] = str(_dval)
        if not (post_data.get("dietary_type") or "").strip():
            try:
                _df = CoreCatalogProfile._meta.get_field("dietary_type")
                _dchoices = [c[0] for c in (_df.choices or [])]
                post_data["dietary_type"] = str(_dchoices[0] if _dchoices else "na")
            except Exception:
                post_data["dietary_type"] = "na"
        # Normalize unit label (e.g. "Piece") -> choice code ("pc")
        _raw_unit = (post_data.get("unit") or "").strip().lower()
        if _raw_unit:
            _unit_choices = list(CoreCatalogProfile._meta.get_field("unit").choices or [])
            for _code, _label in _unit_choices:
                if _raw_unit in (str(_code).lower(), str(_label).lower()):
                    post_data["unit"] = str(_code)
                    break
        form = CoreCatalogForm(post_data, instance=edit_instance)
        if form.is_valid():
            catalogue = form.save(commit=False)
            CataloguePortalService.assign_catalogue_owner_and_channel(
                catalogue, request.user, request.POST.get("owner_id", "").strip(), can_commission
            )
            raw_locations = request.POST.get("delivery_locations_text", "")
            catalogue.delivery_locations = [loc.strip() for loc in raw_locations.split(",") if loc.strip()]
            clamped_scope, was_clamped = enforce_intra_state_scope_for_seller(catalogue.owner or request.user, catalogue.delivery_scope)
            if was_clamped:
                catalogue.delivery_scope = clamped_scope
                messages.warning(request, "Without-GST / Composition sellers can supply intra-state only (Notification 34/2023). Delivery scope set to State.")
            kf_raw = request.POST.get("key_features_text", "")
            catalogue.key_features = [ln.strip() for ln in kf_raw.splitlines() if ln.strip()][:8]
            catalogue.in_box_contents = request.POST.get("in_box_contents", "").strip()
            catalogue.warranty_summary = request.POST.get("warranty_summary", "").strip() or "6 Months Standard Warranty"
            catalogue.return_policy = request.POST.get("return_policy", "").strip() or "7 Days Replacement"
            catalogue.country_of_origin = request.POST.get("country_of_origin", "").strip() or "India"
            catalogue.certifications = request.POST.get("certifications", "").strip()
            catalogue.lead_time_days = max(1, int(request.POST.get("lead_time_days") or 2))
            catalogue.sample_available = bool(request.POST.get("sample_available"))
            catalogue.search_tags = request.POST.get("search_tags", "").strip()
            catalogue.external_source_url = request.POST.get("external_source_url", "").strip()
            if request.POST.get("submit_mode") == "draft":
                catalogue.approval_status = "draft"
            else:
                catalogue.barcode_gtin = post_data.get("barcode_gtin", catalogue.barcode_gtin).strip()
            catalogue.listing_mode = request.POST.get("listing_mode", catalogue.listing_mode) or "both"
            t_mode = request.POST.get("transport_mode", "").strip()
            if t_mode == "brovex_nimbuspost_extra":
                catalogue.transport_included = False
            elif t_mode in {"seller_free", "customer_pickup", "brovex_nimbuspost_free"}:
                catalogue.transport_included = True
            if catalogue.listing_mode != "pos_only" and catalogue.mrp_price and catalogue.base_price and catalogue.base_price > catalogue.mrp_price:
                messages.warning(request, "Selling Price exceeds MRP — please adjust before online approval.")
            catalogue.requires_installation_service = bool(request.POST.get("requires_installation_service"))
            catalogue.amc_eligible = bool(request.POST.get("amc_eligible"))
            _shb = (request.POST.get("service_handled_by") or "SELF").strip().upper()
            catalogue.service_handled_by = _shb if _shb in {"SELF", "THIRD_PARTY", "NONE"} else "SELF"
            catalogue.service_provider_name = (request.POST.get("service_provider_name") or "").strip()[:120]
            catalogue.service_provider_phone = (request.POST.get("service_provider_phone") or "").strip()[:32]
            catalogue.service_sac_code = (request.POST.get("service_sac_code") or "").strip()[:20]
            catalogue.service_category = (request.POST.get("service_category") or "").strip()[:100]
            for _fn, _ml in [("brand_name",150),("return_policy",150),("country_of_origin",80),("in_box_contents",255),("demo_video_url",200)]:
                if _fn in request.POST:
                    _v = (request.POST.get(_fn) or "").strip()[:_ml]
                    if _v or _fn in ("brand_name","in_box_contents","demo_video_url"):
                        setattr(catalogue, _fn, _v)
            if "description" in request.POST:
                catalogue.description = (request.POST.get("description") or "").strip()
            if "sample_available" in request.POST:
                catalogue.sample_available = bool(request.POST.get("sample_available"))
            for _ifn in ("min_order_quantity","lead_time_days","weight_grams"):
                if (request.POST.get(_ifn) or "").strip().isdigit():
                    setattr(catalogue, _ifn, max(0, int(request.POST.get(_ifn))))
            for _dfn in ("length_cm","width_cm","height_cm"):
                if (request.POST.get(_dfn) or "").strip():
                    try: setattr(catalogue, _dfn, max(0, float(request.POST.get(_dfn))))
                    except Exception: pass
            try:
                catalogue.warranty_months = max(0, int(request.POST.get("warranty_months") or 0))
            except (TypeError, ValueError):
                catalogue.warranty_months = 0
            if request.POST.get("gst_percentage") not in (None, ""):
                catalogue.gst_percentage = request.POST.get("gst_percentage")
            if request.POST.get("weight_grams"):
                catalogue.weight_grams = max(1, int(request.POST.get("weight_grams") or 500))
            media_files_list = request.FILES.getlist("media_files")
            media_urls_text = request.POST.get("media_urls_text", "")
            missing_mkt = []
            if catalogue.listing_mode == "pos_only":
                catalogue.approval_status = "approved"
            elif request.POST.get("submit_mode") == "draft":
                catalogue.approval_status = "draft"
            else:
                missing_mkt = _missing_marketplace_fields(catalogue, files=media_files_list, media_urls_text=media_urls_text)
                if missing_mkt:
                    catalogue.approval_status = "draft"
                else:
                    catalogue.approval_status = "approved" if request.user.is_superuser else "pending"
            if catalogue.approval_status == "approved":
                catalogue.is_active = True
            # PART_A1_EXTRA_SAVE
            from decimal import Decimal as _Dec
            def _opt_dec(_val):
                _s = (_val or '').strip()
                if not _s: return None
                try: return _Dec(_s)
                except Exception: return None
            if hasattr(catalogue, 'online_price') and 'online_price' in request.POST:
                catalogue.online_price = _opt_dec(request.POST.get('online_price'))
            if hasattr(catalogue, 'cost_price') and 'cost_price' in request.POST:
                catalogue.cost_price = _opt_dec(request.POST.get('cost_price'))
            if hasattr(catalogue, 'is_tax_inclusive'):
                catalogue.is_tax_inclusive = (request.POST.get('is_tax_inclusive', '1') == '1')
            if hasattr(catalogue, 'manufacturer_details') and 'manufacturer_details' in request.POST:
                catalogue.manufacturer_details = (request.POST.get('manufacturer_details') or '').strip()[:250]
            if hasattr(catalogue, 'default_vendor_name') and 'default_vendor_name' in request.POST:
                catalogue.default_vendor_name = (request.POST.get('default_vendor_name') or '').strip()[:160]
            if hasattr(catalogue, 'trade_channel') and request.POST.get('trade_channel'):
                catalogue.trade_channel = request.POST.get('trade_channel').strip()
            if hasattr(catalogue, 'delivery_scope') and request.POST.get('delivery_scope'):
                raw_scope = request.POST.get('delivery_scope').strip()
                clamped_scope, was_clamped = enforce_intra_state_scope_for_seller(catalogue.owner or request.user, raw_scope)
                catalogue.delivery_scope = clamped_scope
                if was_clamped:
                    messages.warning(request, "Without-GST / Composition sellers can supply intra-state only (Notification 34/2023). Delivery scope set to Single State.")
            if hasattr(catalogue, 'delivery_locations') and ('delivery_locations' in request.POST or 'delivery_locations_text' in request.POST):
                raw_locs = request.POST.get('delivery_locations') if 'delivery_locations' in request.POST else request.POST.get('delivery_locations_text')
                catalogue.delivery_locations = [x.strip() for x in (raw_locs or '').split(',') if x.strip()]
            if hasattr(catalogue, 'dietary_type') and request.POST.get('dietary_type'):
                catalogue.dietary_type = request.POST.get('dietary_type').strip()
            if hasattr(catalogue, 'shelf_life_days') and request.POST.get('shelf_life_days') not in (None, ''):
                try: catalogue.shelf_life_days = max(0, int(request.POST.get('shelf_life_days')))
                except (TypeError, ValueError): pass
            if hasattr(catalogue, 'subscription_discount_pct') and request.POST.get('subscription_discount_pct') not in (None, ''):
                try: catalogue.subscription_discount_pct = float(request.POST.get('subscription_discount_pct'))
                except (TypeError, ValueError): pass
            if hasattr(catalogue, 'transport_included'):
                catalogue.transport_included = bool(request.POST.get('transport_included'))
            if hasattr(catalogue, 'is_expiry_tracked'):
                catalogue.is_expiry_tracked = bool(request.POST.get('is_expiry_tracked'))
            if hasattr(catalogue, 'model_3d_file') and request.FILES.get('model_3d_file'):
                catalogue.model_3d_file = request.FILES['model_3d_file']
            if 'key_features' in request.POST and not (request.POST.get('key_features_text') or '').strip():
                catalogue.key_features = [x.strip() for x in request.POST.get('key_features', '').splitlines() if x.strip()][:8]
            catalogue.save()
            _save_brx_commission_pricing(catalogue, request)
            # A1: Keep Product form lightweight; public Service Directory is managed separately.
            # Save low_stock_threshold, Bulk Pricing Tiers & Key Specifications cleanly
            try:
                _lst = (request.POST.get('low_stock_threshold') or '').strip()
                if _lst:
                    from apps.catalogs.core_catalogs.models import InventoryProfile as _Inv
                    _Inv.objects.filter(catalogue=catalogue).update(low_stock_threshold=max(0, int(_lst)))
            except Exception:
                pass
            try:
                from apps.catalogs.core_catalogs.models import PricingTierProfile as _Tier, SpecificationProfile as _Spec
                _t_names = request.POST.getlist('tier_name')
                _t_mins = request.POST.getlist('tier_min_qty')
                _t_vals = request.POST.getlist('tier_value')
                _t_types = request.POST.getlist('tier_adj_type')
                for _idx in range(len(_t_mins)):
                    _mn = (_t_mins[_idx] or '').strip()
                    _vl = (_t_vals[_idx] if _idx < len(_t_vals) else '').strip()
                    if _mn and _vl:
                        _tn = (_t_names[_idx] if _idx < len(_t_names) else '').strip() or f'Bulk {_mn}+'
                        _tp = (_t_types[_idx] if _idx < len(_t_types) else '').strip() or 'fixed_price'
                        _Tier.objects.create(catalogue=catalogue, tier_name=_tn[:60], min_quantity=max(1, int(_mn)), adjustment_type=_tp, tier_value=_vl, is_active=True)
                _s_keys = request.POST.getlist('spec_key')
                _s_vals = request.POST.getlist('spec_value')
                for _idx in range(min(len(_s_keys), len(_s_vals))):
                    _sk = (_s_keys[_idx] or '').strip()
                    _sv = (_s_vals[_idx] or '').strip()
                    if _sk and _sv:
                        _Spec.objects.create(catalogue=catalogue, spec_group='General', spec_key=_sk[:80], spec_value=_sv[:200], display_order=_idx)
            except Exception:
                pass
            CataloguePortalService.save_inline_catalogue_extras(
                catalogue=catalogue,
                request_user=request.user,
                files=media_files_list,
                media_urls_text=media_urls_text,
                spec_groups=request.POST.getlist("spec_group[]"),
                spec_keys=request.POST.getlist("spec_key[]"),
                spec_values=request.POST.getlist("spec_value[]"),
                initial_stock=request.POST.get("initial_stock", 0),
            )
            # Save optional inline Variants (Size / Color / Pack)
            v_names = request.POST.getlist("variant_name[]")
            v_adjs = request.POST.getlist("variant_price_adj[]")
            v_stocks = request.POST.getlist("variant_stock[]")
            for idx, vn in enumerate(v_names):
                vn = (vn or "").strip()
                if not vn:
                    continue
                try:
                    adj = Decimal(str(v_adjs[idx] if idx < len(v_adjs) and v_adjs[idx] else "0"))
                except Exception:
                    adj = Decimal("0.00")
                try:
                    st = max(0, int(v_stocks[idx] if idx < len(v_stocks) and v_stocks[idx] else 0))
                except Exception:
                    st = 0
                if not CatalogVariantProfile.objects.filter(catalogue=catalogue, variant_name__iexact=vn).exists():
                    base_sku = (catalogue.sku or f"CAT{catalogue.pk}").strip()[:70]
                    v_sku = f"{base_sku}-V{idx+1}-{uuid.uuid4().hex[:4].upper()}"
                    CatalogVariantProfile.objects.create(
                        catalogue=catalogue,
                        variant_name=vn[:150],
                        sku=v_sku,
                        price_adjustment=adj,
                        stock_quantity=st,
                        is_active=True,
                    )
            if missing_mkt:
                messages.warning(
                    request,
                    f"Saved '{catalogue.name}' as Draft. For Online Marketplace approval, please complete: {', '.join(missing_mkt)}."
                )
            elif catalogue.listing_mode == "pos_only":
                messages.success(request, f"POS Item '{catalogue.name}' saved & auto-approved for instant billing.")
            else:
                messages.success(request, f"Catalogue '{catalogue.name}' submitted ({catalogue.get_approval_status_display()}).")
            return redirect("catalogs:core_catalogs:catalogue_workspace")
        else:
            err_parts = [f"{k}: {', '.join(str(x) for x in v)}" for k, v in form.errors.items()]
            messages.error(request, "Could not save catalogue — " + (" | ".join(err_parts) or "Please check required fields."))
    else:
        form = CoreCatalogForm()

    catalogues = ApprovalWorkflowService.attach_threads(CoreCatalogSelector.get_all_catalogues() if can_commission else CoreCatalogSelector.get_owner_catalogues(request.user))
    pos_catalogues = []
    for c in catalogues:
        c.health_info = compute_listing_health_score(c)
        inv = getattr(c, "inventory", None)
        pos_catalogues.append({
            "id": c.pk,
            "name": c.name,
            "sku": c.sku or f"CAT-{c.pk}",
            "barcode": c.barcode_gtin or "",
            "price": float(c.base_price or 0),
            "mrp": float(c.mrp_price or 0),
            "gst_pct": float(c.gst_percentage or 0),
            "listing_mode": c.listing_mode or "both",
            "stock": int(inv.stock_quantity) if inv else 0,
        })
    pos_summary = POSKhataService.get_dashboard_summary(request.user)
    recent_pos_bills = POSBill.objects.filter(seller=request.user).prefetch_related("items")[:10]
    from apps.users.members.models.member_profile import MemberProfile
    assigned_members = [
        {
            "user_id": mp.user_id,
            "name": mp.user.get_full_name().strip() or mp.user.email or mp.user.username,
            "phone": getattr(mp.user, "phone_number", "") or "",
        }
        for mp in MemberProfile.objects.filter(assigned_seller__user=request.user).select_related("user").order_by("id")[:200]
        if mp.user
    ]
    sp = getattr(request.user, "seller_profile", None)
    return render(request, "catalogs/catalogue_form.html" if full_page_new else "catalogs/catalogue_workspace.html", {
        'full_page_new': full_page_new,
        "pos_catalogues_json": json.dumps(pos_catalogues),
        "pos_summary": pos_summary,
        "recent_pos_bills": recent_pos_bills,
        "assigned_members": assigned_members,
        "seller_upi_id": getattr(sp, "upi_id", "") or getattr(sp, "virtual_upi_id", "") or "",
        "seller_store_name": getattr(sp, "store_name", "") or "Brovex Store",
        "current_role": current_role,
        "can_create": can_create,
        "can_commission": can_commission,
        "merchant_owners": merchant_owners,
        "seller_owners": seller_owners,
        "india_locations": INDIA_STATE_DISTRICTS,
        "form": form,
        "catalogues": catalogues,
        "mappable_catalogues": CoreCatalogSelector.get_approved_marketplace_catalogues().order_by("-id")[:60],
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
        if action == "edit_catalogue":
            new_name = request.POST.get("name", "").strip()
            if new_name and new_name.lower() != catalogue.name.lower() and CoreCatalogProfile.objects.filter(name__iexact=new_name).exclude(pk=catalogue.pk).exists():
                messages.error(request, f"A catalogue named '{new_name}' already exists.")
                return redirect("catalogs:core_catalogs:manage_catalogue_details", pk=catalogue.pk)
            if new_name:
                catalogue.name = new_name
            catalogue.brand_name = request.POST.get("brand_name", "").strip()
            if request.POST.get("base_price"):
                catalogue.base_price = request.POST.get("base_price")
            if request.POST.get("mrp_price"):
                catalogue.mrp_price = request.POST.get("mrp_price")
            if request.POST.get("min_order_quantity"):
                catalogue.min_order_quantity = max(1, int(request.POST.get("min_order_quantity") or 1))
            raw_scope = request.POST.get("delivery_scope", catalogue.delivery_scope)
            clamped_scope, was_clamped = enforce_intra_state_scope_for_seller(catalogue.owner or request.user, raw_scope)
            catalogue.delivery_scope = clamped_scope
            if was_clamped:
                messages.warning(request, "Without-GST sellers are restricted to intra-state delivery. Scope set to State.")
            raw_locs = request.POST.get("delivery_locations_text", "")
            catalogue.delivery_locations = [x.strip() for x in raw_locs.split(",") if x.strip()]
            catalogue.lead_time_days = max(1, int(request.POST.get("lead_time_days") or catalogue.lead_time_days or 2))
            catalogue.transport_included = bool(request.POST.get("transport_included"))
            catalogue.description = request.POST.get("description", "").strip()
            new_mode = request.POST.get("listing_mode", "").strip()
            if new_mode in {"both", "pos_only", "website_only"}:
                catalogue.listing_mode = new_mode
            if catalogue.listing_mode == "pos_only":
                catalogue.approval_status = "approved"
            else:
                missing_edit = _missing_marketplace_fields(catalogue)
                if missing_edit:
                    catalogue.approval_status = "draft"
                    messages.warning(
                        request,
                        f"Updated as Draft. Online Marketplace requires: {', '.join(missing_edit)}."
                    )
                else:
                    catalogue.approval_status = "approved" if request.user.is_superuser else "pending"
            catalogue.save()
            if catalogue.listing_mode == "pos_only" or catalogue.approval_status != "draft":
                messages.success(request, f"Catalogue '{catalogue.name}' updated ({catalogue.get_approval_status_display()}).")
        elif action == "save_inventory":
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
            mfile = request.FILES.get("media_file")
            mtype = request.POST.get("media_type", "image")
            if mfile:
                saved_rel = default_storage.save(f"catalogues/media/{uuid.uuid4().hex[:8]}_{mfile.name}", mfile)
                murl = default_storage.url(saved_rel)
                if mfile.name.lower().endswith((".glb", ".gltf")):
                    mtype = "3d_model"
            if murl:
                CataloguePortalService.add_media(catalogue, mtype, murl, request.POST.get("alt_text", "").strip(), bool(request.POST.get("is_primary")), request.POST.get("display_order"))
                messages.success(request, "Media / 3D model added.")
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
        "scope_choices": CoreCatalogProfile._meta.get_field("delivery_scope").choices,
        "variants": catalogue.variants.all().order_by("variant_name"),
        "medias": catalogue.medias.all().order_by("display_order", "-is_primary"),
        "specifications": catalogue.specifications.all().order_by("display_order", "spec_group"),
    })



@login_required
def barcode_lookup_api(request):
    from django.http import JsonResponse
    from apps.catalogs.core_catalogs.services.barcode_lookup_service import BarcodeLookupService

    code = (request.GET.get("code") or request.POST.get("code") or "").strip()
    hint = (request.GET.get("hint") or request.POST.get("hint") or "").strip()
    res = BarcodeLookupService.lookup(code, user=request.user, hint=hint)
    return JsonResponse(res, status=200 if res.get("ok") else 400)


@login_required
def worldwide_search_api(request):
    """Search worldwide GS1 barcode products by name via Open Food Facts (India-first, zero API key)."""
    import json
    import urllib.parse
    import urllib.request
    from django.http import JsonResponse
    from apps.catalogs.core_catalogs.services.barcode_lookup_service import validate_gs1_gtin

    q = (request.GET.get("q") or "").strip()
    if len(q) < 2:
        return JsonResponse({"ok": True, "results": []})

    params = urllib.parse.urlencode({
        "search_terms": q,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "page_size": 12,
        "fields": "code,product_name,brands,quantity,categories,image_front_small_url,image_front_url,generic_name,countries_tags",
    })
    urls = [
        f"https://in.openfoodfacts.org/cgi/search.pl?{params}",
        f"https://world.openfoodfacts.org/cgi/search.pl?{params}",
    ]
    results = []
    seen = set()
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "BrovexMarketplace/1.0 (https://brovex.in)"})
            with urllib.request.urlopen(req, timeout=6.0) as resp:
                if resp.status != 200:
                    continue
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        except Exception:
            continue
        for p in (data.get("products") or []):
            code = str(p.get("code") or "").strip()
            name = (p.get("product_name") or "").strip()
            if not code or not name or code in seen:
                continue
            gs1 = validate_gs1_gtin(code)
            if not gs1.get("is_gs1"):
                continue  # Strict policy: genuine worldwide GS1 barcodes ONLY
            seen.add(code)
            qty_raw = (p.get("quantity") or "").strip()
            brand = (p.get("brands") or "").split(",")[0].strip()[:80]
            results.append({
                "barcode_gtin": code,
                "format": gs1.get("format", "GS1"),
                "country": gs1.get("country", ""),
                "name": name[:160],
                "brand": brand,
                "quantity": qty_raw,
                "image_url": p.get("image_front_url") or p.get("image_front_small_url") or "",
                "thumb_url": p.get("image_front_small_url") or p.get("image_front_url") or "",
                "description": (p.get("generic_name") or "").strip()[:280],
            })
            if len(results) >= 12:
                break
        if len(results) >= 8:
            break

    return JsonResponse({"ok": True, "results": results})


@login_required
def worldwide_bulk_import_api(request):
    """Bulk-import selected verified GS1 products from Worldwide Search into user workspace."""
    import json
    import re as _re
    import uuid as _uuid
    from django.http import JsonResponse
    from apps.catalogs.core_catalogs.services.barcode_lookup_service import validate_gs1_gtin
    from apps.catalogs.catalog_medias.models.catalog_media_profile import CatalogMediaProfile

    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required"}, status=405)

    try:
        payload = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    items = payload.get("items") or []
    if not isinstance(items, list) or not items:
        return JsonResponse({"ok": False, "error": "No items selected."}, status=400)

    created = 0
    skipped_dup = 0
    skipped_invalid = 0
    is_super = bool(getattr(request.user, "is_superuser", False))

    for it in items[:40]:
        code = str(it.get("barcode_gtin") or "").strip()
        name = str(it.get("name") or "").strip()[:180]
        if not code or not name or not validate_gs1_gtin(code).get("is_gs1"):
            skipped_invalid += 1
            continue
        if CoreCatalogProfile.objects.filter(owner=request.user, barcode_gtin__iexact=code).exists():
            skipped_dup += 1
            continue

        # Parse approximate weight in grams from quantity string (e.g. "200 g", "1 kg", "500 ml")
        weight_g = 500
        qty_raw = str(it.get("quantity") or "")
        m = _re.search(r"([0-9]+(?:\.[0-9]+)?)\s*(kg|g|gm|ml|l)\b", qty_raw, _re.I)
        if m:
            try:
                val = float(m.group(1))
                unit_k = m.group(2).lower()
                if unit_k in ("kg", "l"):
                    val *= 1000.0
                if val > 0:
                    weight_g = max(1, int(round(val)))
            except Exception:
                pass

        # Ensure unique name if another record already has exact name
        safe_name = name
        if CoreCatalogProfile.objects.filter(name__iexact=safe_name).exists():
            safe_name = f"{name[:160]} ({code[-4:]})"

        cat = CoreCatalogProfile.objects.create(
            owner=request.user,
            name=safe_name,
            sku=f"WW-{_uuid.uuid4().hex[:8].upper()}",
            barcode_gtin=code,
            brand_name=str(it.get("brand") or "").strip()[:100],
            description=str(it.get("description") or "").strip()[:500],
            base_price=Decimal("0.00"),
            mrp_price=Decimal("0.00"),
            gst_percentage=Decimal("5.00"),
            unit="unit",
            weight_grams=weight_g,
            length_cm=Decimal("10.00"),
            width_cm=Decimal("10.00"),
            height_cm=Decimal("10.00"),
            min_order_quantity=1,
            delivery_scope="all_india",
            trade_channel="both",
            listing_mode="pos_only",
            approval_status="approved" if is_super else "draft",
            is_active=True,
        )
        img_url = str(it.get("image_url") or it.get("thumb_url") or "").strip()
        if img_url.startswith(("http://", "https://")):
            try:
                CatalogMediaProfile.objects.create(catalogue=cat, media_url=img_url, is_primary=True)
            except Exception:
                pass
        created += 1

    return JsonResponse({
        "ok": True,
        "created": created,
        "skipped_dup": skipped_dup,
        "skipped_invalid": skipped_invalid,
        "message": f"Imported {created} GS1 product(s) · Skipped {skipped_dup} duplicate(s), {skipped_invalid} invalid.",
    })
