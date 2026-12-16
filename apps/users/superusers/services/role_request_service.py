from django.db import transaction
from apps.users.superusers.models import RoleUpgradeRequest, RoleRequestMessage, BusinessProfile
from apps.users.members.models import MemberProfile
from apps.users.sellers.models import SellerProfile
from apps.users.merchants.models import MerchantProfile
from apps.users.executives.models import ExecutiveProfile
from apps.finances.commissions.services.executive_incentive_service import ExecutiveIncentiveService


def get_user_current_role(user):
    if getattr(user, 'is_superuser', False):
        return 'superuser'

    latest_approved = (
        RoleUpgradeRequest.objects.filter(user=user, status='approved')
        .order_by('-updated_at', '-id')
        .first()
    )
    if latest_approved:
        return latest_approved.requested_role

    if ExecutiveProfile.objects.filter(user=user, is_active_agent=True).exists():
        return 'executive'
    if MerchantProfile.objects.filter(user=user).exists():
        return 'merchant'
    if SellerProfile.objects.filter(user=user).exists():
        return 'seller'
    if MemberProfile.objects.filter(user=user, is_active_member=True).exists():
        return 'member'
    return 'member'


class RoleUpgradeRequestService:
    """Handles role upgrade requests, two-way clarification threads, and soft role switching."""

    @staticmethod
    @transaction.atomic
    def update_status_and_notify(request_id, action, remarks='', reviewed_by=None, attachment=None):
        try:
            role_req = RoleUpgradeRequest.objects.select_related('user').get(pk=request_id)
            target_user = role_req.user

            if action == 'approve':
                role_req.status = 'approved'
                new_role = role_req.requested_role
                MemberProfile.objects.filter(user=target_user).update(is_active_member=(new_role == 'member'))
                ExecutiveProfile.objects.filter(user=target_user).update(is_active_agent=(new_role == 'executive'))
                referrer = getattr(target_user, 'referred_by', None)
                if new_role == 'seller' and referrer and ExecutiveProfile.objects.filter(user=referrer, is_active_agent=True).exists():
                    cap = ExecutiveIncentiveService.check_executive_seller_capacity(referrer)
                    if not cap.get('can_assign', True):
                        raise ValueError(
                            f"Executive seller capacity limit reached ({cap['current_sellers']}/{cap['max_cap']})."
                        )
                if new_role == 'executive' and getattr(role_req, 'department', '') == 'merchant':
                    rule = ExecutiveIncentiveService.get_active_rule()
                    if not rule.merchant_ops_enabled:
                        raise ValueError("Merchant operations are paused for Phase 1 (first 3 months).")

                if new_role == 'seller':
                    prof, _ = SellerProfile.objects.get_or_create(user=target_user)
                    if role_req.business_name:
                        prof.store_name = role_req.business_name
                    if role_req.gst_number:
                        prof.gstin = role_req.gst_number
                    if role_req.ways_of_working:
                        prof.ways_of_working = role_req.ways_of_working
                    prof.save()
                    if referrer and ExecutiveProfile.objects.filter(user=referrer, is_active_agent=True).exists():
                        ExecutiveIncentiveService.record_gate_incentive(
                            executive=referrer,
                            seller=target_user,
                            gate_type='GATE_1_ONBOARDING',
                            source_ref=f'SELLER_ONBOARD_{target_user.id}',
                            notes=f'Seller approved: {role_req.business_name or target_user.email}',
                        )
                elif new_role == 'merchant':
                    prof, _ = MerchantProfile.objects.get_or_create(user=target_user)
                    if role_req.business_name:
                        prof.business_name = role_req.business_name
                    if role_req.gst_number:
                        prof.gstin = role_req.gst_number
                    if role_req.ways_of_working:
                        prof.ways_of_working = role_req.ways_of_working
                    prof.save()
                elif new_role == 'executive':
                    ExecutiveProfile.objects.get_or_create(user=target_user)
                elif new_role == 'member':
                    MemberProfile.objects.get_or_create(user=target_user)

                # Sync optional KYC fields to BusinessProfile when provided
                if role_req.business_name or any([
                    role_req.gst_number, role_req.pan_number, role_req.aadhaar_number,
                    role_req.udyam_msme_number, role_req.iec_code, role_req.fssai_number,
                    role_req.drug_license_number, role_req.warehouse_fleet_rc, role_req.ways_of_working,
                ]):
                    bp, _ = BusinessProfile.objects.get_or_create(
                        user=target_user,
                        defaults={
                            'company_name': role_req.business_name or target_user.email,
                            'business_address': '',
                            'business_city': '',
                            'business_state': '',
                            'business_pincode': '',
                        },
                    )
                    for fld in [
                        'gst_number', 'pan_number', 'aadhaar_number', 'udyam_msme_number',
                        'iec_code', 'fssai_number', 'drug_license_number', 'warehouse_fleet_rc',
                        'brand_auth_letter', 'cancelled_cheque', 'ways_of_working',
                    ]:
                        val = getattr(role_req, fld, None)
                        if val:
                            setattr(bp, fld, val)
                    if role_req.business_name:
                        bp.company_name = role_req.business_name
                    if role_req.sub_roles:
                        bp.business_type = ', '.join(role_req.sub_roles[:3])
                    bp.save()

            elif action == 'reject':
                role_req.status = 'rejected'
            elif action in ['reconsider', 'reconsidered']:
                role_req.status = 'reconsidered'
            else:
                raise ValueError('Invalid action specified.')

            if remarks:
                role_req.admin_remarks = remarks
            if reviewed_by:
                role_req.reviewed_by = reviewed_by
            role_req.save()

            if reviewed_by and (remarks or attachment):
                RoleRequestMessage.objects.create(
                    role_request=role_req,
                    sender=reviewed_by,
                    message=remarks or f"Status updated to {role_req.get_status_display()}",
                    attachment=attachment,
                )
            return role_req
        except RoleUpgradeRequest.DoesNotExist:
            raise Exception('Role upgrade request not found.')

    @staticmethod
    @transaction.atomic
    def add_thread_message(role_req, sender, message_text='', attachment=None):
        if not message_text and not attachment:
            raise ValueError('Message or attachment is required.')
        return RoleRequestMessage.objects.create(
            role_request=role_req,
            sender=sender,
            message=message_text,
            attachment=attachment,
        )
