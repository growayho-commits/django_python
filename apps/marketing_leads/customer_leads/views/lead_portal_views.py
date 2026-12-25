from apps.marketing_leads.customer_leads.selectors.portal_selectors import LeadPortalSelector
from apps.marketing_leads.customer_leads.services.portal_services import LeadPortalService
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.marketing_leads.customer_leads.models.lead_profile import CustomerLeadProfile
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile
from apps.users.executives.models import ExecutiveProfile
from apps.users.superusers.services.role_request_service import get_user_current_role


def _can_manage_all_leads(user) -> bool:
    if user.is_superuser:
        return True
    if get_user_current_role(user) == "executive":
        return LeadPortalSelector.is_marketing_executive(user)
    return False


@login_required
def rfq_leads_view(request):
    """Submit B2B RFQ quotes and manage incoming customer leads."""
    can_manage_all = _can_manage_all_leads(request.user)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "submit_rfq":
            catalogue_id = request.POST.get("catalogue_id") or None
            catalogue = LeadPortalSelector.get_catalogue_by_id(catalogue_id)
            full_name = request.POST.get("full_name", "").strip() or (request.user.get_full_name() or request.user.email)
            email = request.POST.get("email", "").strip() or request.user.email
            phone = request.POST.get("phone_number", "").strip() or getattr(request.user, "phone_number", "")
            qty = max(1, int(request.POST.get("requested_quantity") or 1))
            target_price = request.POST.get("target_unit_price") or None
            notes = request.POST.get("notes", "").strip()

            lead = LeadPortalService.create_rfq_lead(request.user, catalogue, full_name, email, phone, qty, target_price, notes)
            messages.success(request, f"RFQ #{lead.id} submitted successfully.")

        elif action == "convert_to_cart":
            lead = get_object_or_404(CustomerLeadProfile, pk=request.POST.get("lead_id"), user=request.user)
            if lead.catalogue:
                cart = request.session.get("hm_cart", {})
                cart[str(lead.catalogue.id)] = {
                    "catalogue_id": lead.catalogue.id,
                    "quantity": max(lead.catalogue.min_order_quantity or 1, lead.requested_quantity or 1),
                    "variant_label": f"RFQ #{lead.id}",
                }
                request.session["hm_cart"] = cart
                request.session.modified = True
                LeadPortalService.update_lead_status(lead, "converted")
                messages.success(request, f"RFQ #{lead.id} added to your Cart!")
                return redirect("marketing_leads:carts:my_cart")

        elif action == "update_status":
            lead = get_object_or_404(CustomerLeadProfile, pk=request.POST.get("lead_id"))
            is_cat_owner = lead.catalogue and lead.catalogue.owner_id == request.user.id
            if can_manage_all or is_cat_owner:
                new_status = request.POST.get("status", "")
                if new_status in {c[0] for c in CustomerLeadProfile.STATUS_CHOICES}:
                    LeadPortalService.update_lead_status(lead, new_status)
                    messages.success(request, f"Lead #{lead.id} marked as {lead.get_status_display()}.")

        return redirect("marketing_leads:customer_leads:rfq_leads")

    my_rfqs = LeadPortalSelector.get_my_rfqs(request.user)
    incoming_leads = LeadPortalSelector.get_incoming_leads(request.user, can_manage_all)
    catalogues = LeadPortalSelector.get_approved_catalogues()

    return render(request, "customer_leads/rfq_leads.html", {
        "my_rfqs": my_rfqs,
        "incoming_leads": incoming_leads,
        "catalogues": catalogues,
        "status_choices": CustomerLeadProfile.STATUS_CHOICES,
        "can_manage_all": can_manage_all,
    })


@login_required
def rfq_new_view(request):
    if request.method == "POST":
        return rfq_leads_view(request)
    from apps.catalogs.core_catalogs.models import CoreCatalogProfile
    catalogues = CoreCatalogProfile.objects.all().order_by("name")[:300]
    return render(request, "customer_leads/rfq_form.html", {
        "page_title": "Submit Bulk RFQ",
        "active_nav": "rfq_leads",
        "catalogues": catalogues,
    })
