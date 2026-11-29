from apps.users.executives.models.executive_profile import ExecutiveProfile


class ExecutivePortalSelector:
    @staticmethod
    def get_or_create_profile(user):
        profile, _ = ExecutiveProfile.objects.get_or_create(user=user)
        return profile
