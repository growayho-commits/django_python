from django.db import transaction
from apps.users.superusers.models import RoleUpgradeRequest, RoleRequestMessage
from apps.users.members.models import MemberProfile
from apps.users.sellers.models import SellerProfile
from apps.users.merchants.models import MerchantProfile
from apps.users.executives.models import ExecutiveProfile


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
                if new_role == 'seller':
                    SellerProfile.objects.get_or_create(user=target_user)
                elif new_role == 'merchant':
                    MerchantProfile.objects.get_or_create(user=target_user)
                elif new_role == 'executive':
                    ExecutiveProfile.objects.get_or_create(user=target_user)
                elif new_role == 'member':
                    MemberProfile.objects.get_or_create(user=target_user)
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
