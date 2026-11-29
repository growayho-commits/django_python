from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.portal_services import SuperuserPortalService
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from apps.users.members.models import MemberProfile
from apps.users.sellers.models import SellerProfile
from apps.users.superusers.forms.core_users_forms import (
    GuestLoginForm,
    GuestRegisterForm,
    InAccountRegisterForm,
)
from apps.users.superusers.services.role_request_service import get_user_current_role
from .superuser_views import get_user_dashboard_url

CoreUser = get_user_model()


def _apply_registration_links(new_user, referrer=None):
    """
    Defaults new user to Member. Sets referred_by as reference for all roles,
    and auto-assigns MemberProfile.assigned_seller ONLY when referrer is a Seller.
    """
    SuperuserPortalService.get_or_create_member_and_link_referrer(new_user, referrer)


def guest_home_view(request):
    catalogues = []
    services = []
    providers = []
    q = request.GET.get('q', '').strip()
    cat_id = request.GET.get('category', '').strip()
    pincode = request.GET.get('pincode', '').strip() or None
    district = request.GET.get('district', '').strip() or None
    state = request.GET.get('state', '').strip() or None
    try:
        from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
        from apps.catalogs.core_catalogs.services.delivery_coverage_service import CatalogueDeliveryCoverageService
        qs = SuperuserPortalSelector.get_guest_catalogues(q)
        if cat_id.isdigit():
            qs = qs.filter(category_id=int(cat_id))
        if any([pincode, district, state]):
            qs = CatalogueDeliveryCoverageService.filter_deliverable_catalogues(
                qs, pincode=pincode, district=district, state=state
            )
        catalogues = list(qs[:24])
    except Exception:
        pass
    try:
        from apps.professional_network.service_categries.models.service_categries_model import ServiceListing
        services = SuperuserPortalSelector.get_guest_service_listings(6)
    except Exception:
        pass
    try:
        from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
        providers = SuperuserPortalSelector.get_guest_providers(6)
    except Exception:
        pass
    return render(request, 'superusers/guest_home.html', {
        'catalogues': catalogues,
        'services': services,
        'providers': providers,
        'filters': {'q': q, 'category': cat_id, 'pincode': pincode or ''},
    })


@transaction.atomic
def register_view(request):
    """Supports Mode 1 (Direct Registration) & Mode 2 (Referral Link Registration via ?ref=)."""
    if request.user.is_authenticated:
        return redirect('users:role_dashboard_redirect')

    ref_code = request.GET.get('ref', '').strip()
    if request.method == 'POST':
        form = GuestRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            submitted_ref = form.cleaned_data.get('referral_code', '').strip() or ref_code
            referrer = SuperuserPortalSelector.find_user_by_referral_code(submitted_ref)
            _apply_registration_links(user, referrer=referrer)
            login(request, user)
            request.session.set_expiry(0)
            return redirect('users:role_dashboard_redirect')
    else:
        form = GuestRegisterForm(initial={'referral_code': ref_code})

    return render(request, 'superusers/register.html', {'form': form, 'ref_code': ref_code})


@login_required
@transaction.atomic
def in_account_register_view(request):
    """Supports Mode 3 (In-Account Registration by any logged-in user without logging out)."""
    if request.method == 'POST':
        form = InAccountRegisterForm(request.POST)
        if form.is_valid():
            new_user = form.save()
            _apply_registration_links(new_user, referrer=request.user)
            messages.success(request, f'User {new_user.email} registered successfully.')
            return redirect('users:network_tree')
    else:
        form = InAccountRegisterForm()

    return render(request, 'superusers/in_account_register.html', {
        'form': form,
        'dashboard_url': get_user_dashboard_url(request.user),
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect('users:role_dashboard_redirect')

    if request.method == 'POST':
        form = GuestLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=email, password=password)
            if user is not None:
                login(request, user)
                request.session.set_expiry(0)
                return redirect('users:role_dashboard_redirect')
            form.add_error(None, 'Invalid email or password')
    else:
        form = GuestLoginForm()
    return render(request, 'superusers/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('users:login')