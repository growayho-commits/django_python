from apps.marketing_leads.push_notifications.models.notification_profile import PushNotificationProfile


class NotificationPortalService:
    @staticmethod
    def mark_all_read(user):
        PushNotificationProfile.objects.filter(user=user, is_read=False).update(is_read=True)

    @staticmethod
    def send_notification(recipient, title: str, message: str):
        return PushNotificationProfile.objects.create(user=recipient, title=title, message=message)
