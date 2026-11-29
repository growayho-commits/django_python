from apps.users.executives.models import ExecutiveProfile


def get_executive_activities(user) -> set[str]:
    exec_profile = ExecutiveProfile.objects.filter(user=user).first()
    return set(getattr(exec_profile, "assigned_activities", []) or [])
