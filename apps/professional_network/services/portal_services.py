from django.utils import timezone
from django.shortcuts import get_object_or_404
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile
from apps.professional_network.enquiries.models.enquiry import SkillEnquiry
from apps.professional_network.profiles.models.availability import ProviderAvailability
from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
from apps.professional_network.ratings.models.review import SkillRating
from apps.professional_network.service_categries.models.service_categries_model import ServiceCategory


class ServicePortalService:

    @staticmethod
    def _record_service_commission(enq):
        from decimal import Decimal
        from django.contrib.auth import get_user_model
        from apps.finances.commissions.models.commission_profile import CommissionProfile
        from apps.finances.services.finance_portal_service import FinancePortalService

        svc_ref = f"SVC-{enq.pk}"
        if CommissionProfile.objects.filter(order_id=svc_ref).exists():
            return
        total = Decimal(str(enq.quoted_price or enq.provider_profile.starting_fee or 0))
        if total <= 0:
            return
        platform_comm = (total * Decimal("0.10")).quantize(Decimal("0.01"))
        provider_share = (total - platform_comm).quantize(Decimal("0.01"))
        su = get_user_model().objects.filter(is_superuser=True).order_by("id").first()
        if su:
            CommissionProfile.objects.create(
                vendor=su, order_ref=None, order_id=svc_ref, recipient_role="superuser",
                total_amount=total, commission_percentage=Decimal("10.00"),
                commission_amount=platform_comm, payout_status="approved",
            )
        CommissionProfile.objects.create(
            vendor=enq.provider_profile.user, order_ref=None, order_id=svc_ref, recipient_role="seller",
            total_amount=total, commission_percentage=Decimal("90.00"),
            commission_amount=provider_share, payout_status="pending",
        )
        try:
            FinancePortalService.credit_loyalty_points(enq.sender, max(1, int(float(total) * 0.01)), f"Service Reward {svc_ref}")
        except Exception:
            pass
    @staticmethod
    def send_enquiry(user, prof, msg, booking_date=None, booking_slot=""):
        from apps.common.services.anti_bypass_service import sanitize_and_flag
        msg, _flagged = sanitize_and_flag(msg)
        enq = SkillEnquiry.objects.create(
            sender=user, provider_profile=prof, message=msg,
            booking_date=booking_date or None, booking_slot=booking_slot or "",
            booking_status="pending",
        )
        if prof.user_id != user.id:
            slot_info = f" | Slot: {booking_date} {booking_slot}" if booking_date else ""
            PushNotificationProfile.objects.create(
                user=prof.user,
                title=f"New Service Enquiry: {prof.skill_title}",
                message=f"{user.email}: {msg[:150]}{slot_info}",
            )
        return enq

    @staticmethod
    def reply_to_enquiry(provider_user, enquiry_id, quoted_price, reply_msg, booking_status="quoted"):
        enq = get_object_or_404(SkillEnquiry, pk=enquiry_id, provider_profile__user=provider_user)
        if quoted_price not in (None, ""):
            enq.quoted_price = quoted_price
        if reply_msg:
            enq.provider_reply = reply_msg
        if booking_status in {"pending", "quoted", "confirmed", "rescheduled", "completed"}:
            enq.booking_status = booking_status
            if booking_status == "completed":
                enq.is_completed = True
        enq.replied_at = timezone.now()
        enq.save()
        if enq.is_completed:
            ServicePortalService._record_service_commission(enq)
        PushNotificationProfile.objects.create(
            user=enq.sender,
            title=f"Quote / Slot Update: {enq.provider_profile.skill_title}",
            message=f"Status: {enq.get_booking_status_display()} | Quote: {enq.quoted_price or 'N/A'} | {reply_msg[:120]}",
        )
        return enq

    @staticmethod
    def update_buyer_enquiry_status(buyer_user, enquiry_id, new_status):
        enq = get_object_or_404(SkillEnquiry, pk=enquiry_id, sender=buyer_user)
        if new_status in {"confirmed", "completed"}:
            enq.booking_status = new_status
            if new_status == "completed":
                enq.is_completed = True
            enq.save()
            if enq.is_completed:
                ServicePortalService._record_service_commission(enq)
        return enq

    @staticmethod
    def submit_rating(user, prof, enquiry_id, stars, feedback):
        enq = SkillEnquiry.objects.filter(pk=enquiry_id, sender=user, provider_profile=prof).first()
        if enq and not hasattr(enq, "rating"):
            return SkillRating.objects.create(
                enquiry=enq, customer=user, provider_profile=prof, stars=max(1, min(5, int(stars or 5))), feedback=feedback
            )
        return None

    @staticmethod
    def create_service_profile(user, category_id, skill_title, hsn_code, description, exp_years, starting_fee, city, pincode, scope, locs, auto_approve, initial_status=None):
        cat = ServiceCategory.objects.filter(pk=category_id).first() if category_id else None
        status_val = initial_status if initial_status in {"draft", "pending", "approved"} else ("approved" if auto_approve else "pending")
        prof = ProfessionalProfile.objects.create(
            user=user, service_category=cat, skill_title=skill_title, hsn_service_code=hsn_code,
            description=description, experience_years=exp_years, starting_fee=starting_fee,
            city=city, pincode=pincode, delivery_scope=scope, delivery_locations=locs,
            approval_status=status_val, is_verified=(status_val == "approved"),
        )
        from apps.professional_network.services.service_ai_helper import build_default_service_metadata
        meta = build_default_service_metadata(skill_title, starting_fee)
        prof.service_inclusions = meta['service_inclusions']
        prof.service_exclusions = meta['service_exclusions']
        prof.service_packages = meta['service_packages']
        prof.save(update_fields=['service_inclusions', 'service_exclusions', 'service_packages'])
        ProviderAvailability.objects.get_or_create(profile=prof)
        return prof

    @staticmethod
    def _parse_holidays(raw_text):
        items = []
        for line in (raw_text or "").replace(",", "\n").splitlines():
            line = line.strip()
            if line:
                items.append(line)
        return items

    @staticmethod
    def toggle_availability(
        user, profile_id, is_available, is_on_leave, working_hours,
        break_hours="", weekly_off_days="Sunday", leave_from=None, leave_to=None,
        leave_reason="", holiday_list_text="", cutoff_time="", slot_duration_mins=60,
        is_emergency_24x7=False, auto_reply_notice="",
    ):
        prof = get_object_or_404(ProfessionalProfile, pk=profile_id, user=user)
        avail, _ = ProviderAvailability.objects.get_or_create(profile=prof)
        avail.is_available = is_available
        avail.is_on_leave = is_on_leave
        if working_hours:
            avail.working_hours = working_hours
        avail.break_hours = break_hours
        avail.weekly_off_days = weekly_off_days
        avail.leave_from = leave_from or None
        avail.leave_to = leave_to or None
        avail.leave_reason = leave_reason
        avail.holiday_list = ServicePortalService._parse_holidays(holiday_list_text)
        avail.cutoff_time = cutoff_time
        avail.slot_duration_mins = max(10, int(slot_duration_mins or 60))
        avail.is_emergency_24x7 = is_emergency_24x7
        avail.auto_reply_notice = auto_reply_notice
        avail.approval_status = "approved" if user.is_superuser else "pending"
        avail.save()
        return avail

    @staticmethod
    def moderate_availability(availability_id, new_status, reviewer, remarks=""):
        avail = get_object_or_404(ProviderAvailability, pk=availability_id)
        avail.approval_status = new_status
        avail.reviewed_by = reviewer
        if remarks:
            avail.admin_remarks = remarks
        avail.save()
        PushNotificationProfile.objects.create(
            user=avail.profile.user,
            title=f"Service Schedule {new_status.title()}",
            message=f"Your timing/leave/holiday update for '{avail.profile.skill_title}' was {new_status}.",
        )
        return avail

    @staticmethod
    def moderate_service(profile_id, new_status, reviewer=None, remarks="", attachment=None):
        from apps.common.services.approval_workflow_service import ApprovalWorkflowService
        prof = get_object_or_404(ProfessionalProfile, pk=profile_id)
        ApprovalWorkflowService.moderate(prof, new_status, reviewer, remarks, attachment)
        new_status = prof.approval_status
        PushNotificationProfile.objects.create(
            user=prof.user,
            title=f"Service Profile {new_status.title()}",
            message=f"Your service '{prof.skill_title}' has been {new_status}.",
        )
        return prof


    @staticmethod
    def toggle_verified(profile_id):
        from django.shortcuts import get_object_or_404
        from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
        prof = get_object_or_404(ProfessionalProfile, pk=profile_id)
        prof.is_verified = not prof.is_verified
        prof.save(update_fields=["is_verified"])
        return prof


    @staticmethod
    def generate_available_slots(avail, target_date=None):
        """Returns bookable time slots excluding weekly off, leave range, and holidays."""
        from datetime import date, datetime, timedelta
        if not avail or getattr(avail, "approval_status", "") != "approved":
            return []
        d = target_date or date.today()
        if getattr(avail, "is_on_leave", False):
            return []
        if avail.leave_from and avail.leave_to and avail.leave_from <= d <= avail.leave_to:
            return []
        holidays = [str(h) for h in (avail.holiday_list or [])]
        if any(d.isoformat() in h for h in holidays):
            return []
        off_days = [x.strip().lower() for x in (avail.weekly_off_days or "").split(",") if x.strip()]
        if d.strftime("%A").lower() in off_days or d.strftime("%a").lower() in off_days:
            return []
        step = max(15, int(avail.slot_duration_mins or 60))
        slots = []
        try:
            parts = [p.strip() for p in (avail.working_hours or "9:00 AM - 6:00 PM").split("-")]
            start_dt = datetime.combine(d, datetime.strptime(parts[0], "%I:%M %p").time())
            end_dt = datetime.combine(d, datetime.strptime(parts[1], "%I:%M %p").time())
            cur = start_dt
            while cur + timedelta(minutes=step) <= end_dt:
                slots.append(cur.strftime("%I:%M %p"))
                cur += timedelta(minutes=step)
        except Exception:
            slots = ["09:00 AM", "11:00 AM", "02:00 PM", "04:00 PM"]
        return slots
