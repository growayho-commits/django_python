from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.common.services.approval_workflow_service import ApprovalWorkflowService
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile, SERVICE_SCOPE_CHOICES
from apps.professional_network.selectors.portal_selectors import ServicePortalSelector
from apps.professional_network.services.portal_services import ServicePortalService
from apps.professional_network.views.directory_views import _can_approve_services


@login_required
def service_workspace_view(request):
    """Service Provider Workspace: draft/submit services, cyclic clarification threads, and moderation."""
    can_approve = _can_approve_services(request.user)

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "create_service":
            skill_title = request.POST.get("skill_title", "").strip()
            description = request.POST.get("description", "").strip()
            raw_locs = request.POST.get("delivery_locations_text", "")
            locs = [loc.strip() for loc in raw_locs.split(",") if loc.strip()]
            init_status = "draft" if request.POST.get("submit_mode") == "draft" else None
            if skill_title and description:
                prof = ServicePortalService.create_service_profile(
                    request.user,
                    request.POST.get("service_category_id") or None,
                    skill_title,
                    request.POST.get("hsn_service_code", "").strip(),
                    description,
                    max(0, int(request.POST.get("experience_years") or 0)),
                    request.POST.get("starting_fee") or 0,
                    request.POST.get("city", "").strip(),
                    request.POST.get("pincode", "").strip(),
                    request.POST.get("delivery_scope", "district"),
                    locs,
                    request.user.is_superuser,
                    initial_status=init_status,
                )
                messages.success(request, f"Service '{prof.skill_title}' saved ({prof.get_approval_status_display()}).")

        elif action == "submit_service_approval":
            prof = get_object_or_404(ProfessionalProfile, pk=request.POST.get("target_id"))
            if can_approve or prof.user_id == request.user.id:
                ApprovalWorkflowService.submit_for_approval(prof)
                messages.success(request, f"Service '{prof.skill_title}' submitted for approval.")

        elif action == "service_thread_reply":
            prof = get_object_or_404(ProfessionalProfile, pk=request.POST.get("target_id"))
            if can_approve or prof.user_id == request.user.id:
                msg_text = request.POST.get("message", "").strip()
                attachment = request.FILES.get("attachment")
                if msg_text or attachment:
                    mark_rec = can_approve and (request.POST.get("mark_reconsider") == "1")
                    ApprovalWorkflowService.add_message(prof, request.user, msg_text, attachment, mark_reconsider=mark_rec)
                    messages.success(request, "Clarification comment sent.")
                else:
                    messages.error(request, "Please enter a comment or attach a file.")

        elif action == "reply_enquiry":
            ServicePortalService.reply_to_enquiry(
                request.user,
                request.POST.get("enquiry_id"),
                request.POST.get("quoted_price") or None,
                request.POST.get("provider_reply", "").strip(),
                request.POST.get("booking_status", "quoted"),
            )
            messages.success(request, "Quote / Slot reply sent to buyer.")

        elif action == "update_availability":
            prof = ServicePortalSelector.get_profile_detail(request.POST.get("profile_id"))
            ServicePortalService.toggle_availability(
                request.user, prof.pk,
                bool(request.POST.get("is_available")),
                bool(request.POST.get("is_on_leave")),
                request.POST.get("working_hours", "9:00 AM - 6:00 PM").strip(),
            )
            messages.success(request, f"Availability updated for '{prof.skill_title}'.")

        elif action == "moderate_provider" and can_approve:
            new_status = request.POST.get("approval_status")
            if new_status in {"approved", "rejected", "pending", "reconsidered"}:
                prof = ServicePortalService.moderate_service(
                    request.POST.get("profile_id"),
                    new_status,
                    reviewer=request.user,
                    remarks=request.POST.get("admin_remarks", "").strip(),
                    attachment=request.FILES.get("attachment"),
                )
                messages.success(request, f"Service '{prof.skill_title}' marked {prof.get_approval_status_display()}.")

        elif action == "toggle_verified" and can_approve:
            prof = ServicePortalService.toggle_verified(request.POST.get("profile_id"))
            messages.info(request, f"Verified badge updated for '{prof.skill_title}'.")

        return redirect("professional_network:service_workspace")

    my_services, received_enquiries, all_services = ServicePortalSelector.get_workspace_data(request.user, can_approve)
    my_services = ApprovalWorkflowService.attach_threads(my_services)
    all_services = ApprovalWorkflowService.attach_threads(all_services)
    return render(request, "professional_network/service_workspace.html", {
        "can_approve": can_approve,
        "my_services": my_services,
        "received_enquiries": received_enquiries,
        "all_services": all_services,
        "categories": ServicePortalSelector.get_active_service_categories(),
        "scope_choices": SERVICE_SCOPE_CHOICES,
    })
