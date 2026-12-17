from django.contrib.auth import authenticate, login, logout
from django.db import transaction
from django.shortcuts import redirect, render

from apps.users.superusers.forms.core_users_forms import GuestLoginForm, GuestRegisterForm
from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.portal_services import SuperuserPortalService


@transaction.atomic
def common_auth_portal_view(request, default_panel: str = "login"):
    """Combined Login & Register portal: Left/Right on Desktop, Top/Bottom on Mobile."""
    if request.user.is_authenticated:
        return redirect("/api/v1/catalogs/core_catalogs/marketplace/")

    ref_code = request.GET.get("ref", "").strip()
    active_panel = default_panel
    login_form = GuestLoginForm()
    register_form = GuestRegisterForm(initial={"referral_code": ref_code})

    if request.method == "POST":
        auth_action = request.POST.get("auth_action", default_panel)
        active_panel = auth_action

        if auth_action == "register":
            register_form = GuestRegisterForm(request.POST)
            if register_form.is_valid():
                user = register_form.save()
                submitted_ref = register_form.cleaned_data.get("referral_code", "").strip() or ref_code
                referrer = SuperuserPortalSelector.find_user_by_referral_code(submitted_ref)
                SuperuserPortalService.get_or_create_member_and_link_referrer(user, referrer)
                login(request, user)
                request.session.set_expiry(0)
                return redirect("/api/v1/catalogs/core_catalogs/marketplace/")
        else:
            login_form = GuestLoginForm(request.POST)
            if login_form.is_valid():
                email = login_form.cleaned_data.get("email")
                password = login_form.cleaned_data.get("password")
                user = authenticate(request, username=email, password=password)
                if user is not None:
                    login(request, user)
                    request.session.set_expiry(0)
                    next_url = request.GET.get("next") or request.POST.get("next")
                    return redirect(next_url or "/api/v1/catalogs/core_catalogs/marketplace/")
                login_form.add_error(None, "Invalid email or password")

    return render(request, "common/auth_portal.html", {
        "login_form": login_form,
        "register_form": register_form,
        "ref_code": ref_code,
        "active_panel": active_panel,
    })


def login_view(request):
    return common_auth_portal_view(request, default_panel="login")


def register_view(request):
    return common_auth_portal_view(request, default_panel="register")


def logout_view(request):
    logout(request)
    return redirect("common:login")
