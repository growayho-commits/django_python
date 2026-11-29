from django.contrib.auth import get_user_model
from django.db.models import Q
from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile


class NotificationPortalSelector:
    @staticmethod
    def get_recipient_by_email(email: str):
        return get_user_model().objects.filter(email__iexact=email).first() if email else None

    @staticmethod
    def get_inbox_notifications(user):
        return PushNotificationProfile.objects.filter(Q(user=user) | Q(user__isnull=True)).order_by("-sent_at")

    @staticmethod
    def get_notifications_for_user(user):
        return PushNotificationProfile.objects.all() if user.is_superuser else PushNotificationProfile.objects.filter(user=user)
