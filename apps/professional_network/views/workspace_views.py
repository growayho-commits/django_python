from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from apps.common.services.approval_workflow_service import ApprovalWorkflowService
from apps.professional_network.profiles.models.skill_profile import ProfessionalMedia, ProfessionalProfile, SERVICE_SCOPE_CHOICES
from apps.professional_network.selectors.portal_selectors import ServicePortalSelector
from apps.professional_network.services.portal_services import ServicePortalService
from apps.professional_network.profiles.models.availability import ProviderAvailability
from apps.professional_network.views.directory_views import _can_approve_services
from apps.users.superusers.models.business_profile import BusinessSchedule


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
                img_url = request.POST.get("image_url", "").strip()
                if img_url:
                    prof.image_url = img_url[:500]
                    prof.save(update_fields=["image_url"])
                for gf in request.FILES.getlist("gallery_files"):
                    ProfessionalMedia.objects.create(profile=prof, media_type="image", file=gf, caption=prof.skill_title[:200])
                img_url = request.POST.get("image_url", "").strip()
                if img_url:
                    prof.image_url = img_url[:500]
                    prof.save(update_fields=["image_url"])
                for gf in request.FILES.getlist("gallery_files"):
                    ProfessionalMedia.objects.create(profile=prof, media_type="image", file=gf, caption=prof.skill_title[:200])
                messages.success(request, f"Service '{prof.skill_title}' saved ({prof.get_approval_status_display()}).")

        elif action == "delete_service":
            prof = get_object_or_404(ProfessionalProfile, pk=request.POST.get("profile_id"))
            if can_approve or request.user.is_superuser or prof.user_id == request.user.id:
                sname = prof.skill_title
                try:
                    prof.delete()
                    messages.success(request, f"Service '{sname}' deleted.")
                except Exception:
                    prof.is_active = False
                    prof.save(update_fields=["is_active"])
                    messages.warning(request, f"Service '{sname}' is linked to bookings, so it was archived instead.")
            else:
                messages.error(request, "You do not have permission to delete this service.")
            return redirect(request.path)

        elif action == "edit_service":
            prof = get_object_or_404(ProfessionalProfile, pk=request.POST.get("profile_id"))
            if request.user.is_superuser or prof.user_id == request.user.id:
                if request.POST.get("skill_title", "").strip():
                    prof.skill_title = request.POST.get("skill_title", "").strip()
                if request.POST.get("service_category_id"):
                    prof.service_category_id = request.POST.get("service_category_id")
                if request.POST.get("starting_fee"):
                    prof.starting_fee = request.POST.get("starting_fee")
                prof.hsn_service_code = request.POST.get("hsn_service_code", "").strip()
                prof.city = request.POST.get("city", "").strip()
                prof.pincode = request.POST.get("pincode", "").strip()
                prof.delivery_scope = request.POST.get("delivery_scope", prof.delivery_scope)
                raw_locs = request.POST.get("delivery_locations_text", "")
                prof.delivery_locations = [x.strip() for x in raw_locs.split(",") if x.strip()]
                if request.POST.get("description", "").strip():
                    prof.description = request.POST.get("description", "").strip()
                if request.POST.get("image_url", "").strip():
                    prof.image_url = request.POST.get("image_url", "").strip()[:500]
                for gf in request.FILES.getlist("gallery_files"):
                    ProfessionalMedia.objects.create(profile=prof, media_type="image", file=gf, caption=prof.skill_title[:200])
                if request.POST.get("image_url", "").strip():
                    prof.image_url = request.POST.get("image_url", "").strip()[:500]
                for gf in request.FILES.getlist("gallery_files"):
                    ProfessionalMedia.objects.create(profile=prof, media_type="image", file=gf, caption=prof.skill_title[:200])
                prof.approval_status = "approved" if request.user.is_superuser else "pending"
                prof.save()
                messages.success(request, f"Service '{prof.skill_title}' updated ({prof.get_approval_status_display()}).")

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
            avail = ServicePortalService.toggle_availability(
                request.user, prof.pk,
                bool(request.POST.get("is_available")),
                bool(request.POST.get("is_on_leave")),
                request.POST.get("working_hours", "9:00 AM - 6:00 PM").strip(),
                break_hours=request.POST.get("break_hours", "").strip(),
                weekly_off_days=request.POST.get("weekly_off_days", "Sunday").strip(),
                leave_from=request.POST.get("leave_from") or None,
                leave_to=request.POST.get("leave_to") or None,
                leave_reason=request.POST.get("leave_reason", "").strip(),
                holiday_list_text=request.POST.get("holiday_list_text", "").strip(),
                cutoff_time=request.POST.get("cutoff_time", "").strip(),
                slot_duration_mins=request.POST.get("slot_duration_mins") or 60,
                is_emergency_24x7=bool(request.POST.get("is_emergency_24x7")),
                auto_reply_notice=request.POST.get("auto_reply_notice", "").strip(),
            )
            messages.success(request, f"Schedule updated for '{prof.skill_title}' ({avail.get_approval_status_display()}).")

        elif action == "moderate_availability" and (request.user.is_superuser or can_approve):
            new_status = request.POST.get("approval_status")
            if new_status in {"approved", "rejected", "pending"}:
                avail = ServicePortalService.moderate_availability(
                    request.POST.get("availability_id"), new_status, request.user, request.POST.get("admin_remarks", "").strip()
                )
                messages.success(request, f"Service schedule for '{avail.profile.skill_title}' marked {avail.get_approval_status_display()}.")

        elif action == "update_business_schedule":
            sched, _ = BusinessSchedule.objects.get_or_create(user=request.user)
            sched.is_open = bool(request.POST.get("is_open"))
            sched.is_on_leave = bool(request.POST.get("is_on_leave"))
            sched.working_hours = request.POST.get("working_hours", "9:00 AM - 8:00 PM").strip() or "9:00 AM - 8:00 PM"
            sched.break_hours = request.POST.get("break_hours", "").strip()
            sched.weekly_off_days = request.POST.get("weekly_off_days", "Sunday").strip()
            sched.leave_from = request.POST.get("leave_from") or None
            sched.leave_to = request.POST.get("leave_to") or None
            sched.leave_reason = request.POST.get("leave_reason", "").strip()
            sched.holiday_list = ServicePortalService._parse_holidays(request.POST.get("holiday_list_text", ""))
            sched.dispatch_cutoff_time = request.POST.get("dispatch_cutoff_time", "").strip()
            sched.is_emergency_24x7 = bool(request.POST.get("is_emergency_24x7"))
            sched.auto_reply_notice = request.POST.get("auto_reply_notice", "").strip()
            sched.approval_status = "approved" if request.user.is_superuser else "pending"
            sched.save()
            messages.success(request, f"Business schedule saved ({sched.get_approval_status_display()}).")

        elif action == "moderate_business_schedule" and (request.user.is_superuser or can_approve):
            new_status = request.POST.get("approval_status")
            if new_status in {"approved", "rejected", "pending"}:
                sched = get_object_or_404(BusinessSchedule, pk=request.POST.get("schedule_id"))
                sched.approval_status = new_status
                sched.reviewed_by = request.user
                sched.admin_remarks = request.POST.get("admin_remarks", "").strip()
                sched.save()
                messages.success(request, f"Business schedule for {sched.user.email} marked {sched.get_approval_status_display()}.")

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
        elif action == "toggle_brand_authorized" and can_approve:
            from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
            prof = get_object_or_404(ProfessionalProfile, pk=request.POST.get("profile_id"))
            prof.is_brand_authorized = not prof.is_brand_authorized
            prof.save(update_fields=["is_brand_authorized"])
            messages.info(request, f"Brand Authorized badge updated for '{prof.skill_title}'.")

        return redirect("professional_network:service_workspace")

    my_services, received_enquiries, all_services = ServicePortalSelector.get_workspace_data(request.user, can_approve)
    my_services = ApprovalWorkflowService.attach_threads(my_services)
    all_services = ApprovalWorkflowService.attach_threads(all_services)
    business_schedule = BusinessSchedule.objects.filter(user=request.user).first()
    pending_service_schedules = ProviderAvailability.objects.filter(approval_status="pending").select_related("profile", "profile__user") if (request.user.is_superuser or can_approve) else []
    pending_business_schedules = BusinessSchedule.objects.filter(approval_status="pending").select_related("user") if (request.user.is_superuser or can_approve) else []
    return render(request, "professional_network/service_workspace.html", {
        "business_schedule": business_schedule,
        "pending_service_schedules": pending_service_schedules,
        "pending_business_schedules": pending_business_schedules,
        "can_approve": can_approve,
        "my_services": my_services,
        "received_enquiries": received_enquiries,
        "all_services": all_services,
        "categories": ServicePortalSelector.get_active_service_categories(),
        "scope_choices": SERVICE_SCOPE_CHOICES,
    })


@login_required

def _apply_part_a2_svc_fields(prof, request):
    # PART_A2_SVC_FIELDS
    from decimal import Decimal as _D
    for _fn, _ml in [("service_mode",40),("price_unit",40),("turnaround_time",120),("working_hours",120),("service_warranty",180),("demo_video_url",500)]:
        if hasattr(prof, _fn) and _fn in request.POST:
            setattr(prof, _fn, (request.POST.get(_fn) or "").strip()[:_ml])
    for _tf in ("whats_included", "whats_excluded"):
        if hasattr(prof, _tf) and _tf in request.POST:
            setattr(prof, _tf, (request.POST.get(_tf) or "").strip())
    if hasattr(prof, "get_best_quote"):
        prof.get_best_quote = bool(request.POST.get("get_best_quote"))
    if hasattr(prof, "is_tax_inclusive"):
        prof.is_tax_inclusive = (request.POST.get("is_tax_inclusive", "0") == "1")
    if hasattr(prof, "gst_percentage") and request.POST.get("gst_percentage") not in (None, ""):
        try: prof.gst_percentage = _D(str(request.POST.get("gst_percentage")).strip())
        except Exception: pass
    if hasattr(prof, "visiting_charge") and "visiting_charge" in request.POST:
        _vc = (request.POST.get("visiting_charge") or "").strip()
        try: prof.visiting_charge = _D(_vc) if _vc else None
        except Exception: prof.visiting_charge = None

def service_form_view(request, pk=None):
    """Full-Page Create/Edit Service view (replaces popup modal)."""
    prof = None
    if pk is not None:
        prof = get_object_or_404(ProfessionalProfile, pk=pk)
        if not (request.user.is_superuser or prof.user_id == request.user.id):
            messages.error(request, "You do not have permission to edit this service.")
            return redirect("professional_network:service_workspace")

    if request.method == "POST":
        skill_title = request.POST.get("skill_title", "").strip()
        description = request.POST.get("description", "").strip()
        raw_locs = request.POST.get("delivery_locations_text", "")
        locs = [loc.strip() for loc in raw_locs.split(",") if loc.strip()]
        is_draft = request.POST.get("submit_mode") == "draft"
        img_url = request.POST.get("image_url", "").strip()

        if not skill_title or not description:
            messages.error(request, "Service title and description are required.")
        elif prof is None:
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
                initial_status="draft" if is_draft else None,
            )
            if img_url:
                prof.image_url = img_url[:500]
            _apply_part_a2_svc_fields(prof, request)
            prof.save()
            _cap = (request.POST.get("gallery_caption") or "").strip()[:200]
            for gf in request.FILES.getlist("gallery_files"):
                ProfessionalMedia.objects.create(profile=prof, media_type="image", file=gf, caption=_cap or prof.skill_title[:200])
            messages.success(request, f"Service '{prof.skill_title}' saved ({prof.get_approval_status_display()}).")
            return redirect("professional_network:service_workspace")
        else:
            prof.skill_title = skill_title
            if request.POST.get("service_category_id"):
                prof.service_category_id = request.POST.get("service_category_id")
            if request.POST.get("starting_fee"):
                prof.starting_fee = request.POST.get("starting_fee")
            prof.hsn_service_code = request.POST.get("hsn_service_code", "").strip()
            prof.experience_years = max(0, int(request.POST.get("experience_years") or 0))
            prof.city = request.POST.get("city", "").strip()
            prof.pincode = request.POST.get("pincode", "").strip()
            prof.delivery_scope = request.POST.get("delivery_scope", prof.delivery_scope)
            prof.delivery_locations = locs
            prof.description = description
            if img_url:
                prof.image_url = img_url[:500]
            _cap = (request.POST.get("gallery_caption") or "").strip()[:200]
            for gf in request.FILES.getlist("gallery_files"):
                ProfessionalMedia.objects.create(profile=prof, media_type="image", file=gf, caption=_cap or prof.skill_title[:200])
            _apply_part_a2_svc_fields(prof, request)
            if is_draft:
                prof.approval_status = "draft"
            else:
                prof.approval_status = "approved" if request.user.is_superuser else "pending"
            prof.save()
            messages.success(request, f"Service '{prof.skill_title}' updated ({prof.get_approval_status_display()}).")
            return redirect("professional_network:service_workspace")

    delivery_locations_text = ", ".join(prof.delivery_locations) if (prof and prof.delivery_locations) else ""
    return render(request, "professional_network/service_form.html", {
        "prof": prof,
        "is_edit": prof is not None,
        "categories": ServicePortalSelector.get_active_service_categories(),
        "scope_choices": SERVICE_SCOPE_CHOICES,
        "delivery_locations_text": delivery_locations_text,
        "prefill_title": (request.GET.get("name") or "").strip(),
        "prefill_sac": (request.GET.get("sac") or "").strip(),
        "gallery_items": prof.media_items.all()[:12] if (prof and hasattr(prof, "media_items")) else [],
    })
