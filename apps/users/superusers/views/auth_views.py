from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import redirect, render

from apps.users.superusers.forms.core_users_forms import InAccountRegisterForm
from apps.users.superusers.selectors.portal_selectors import SuperuserPortalSelector
from apps.users.superusers.services.portal_services import SuperuserPortalService
from .superuser_views import get_user_dashboard_url

CoreUser = get_user_model()


def _apply_registration_links(new_user, referrer=None):
    SuperuserPortalService.get_or_create_member_and_link_referrer(new_user, referrer)


def guest_home_view(request):
    if request.method == 'POST' and request.POST.get('action') == 'quick_lead':
        try:
            from apps.marketing_leads.customer_leads.models.lead_profile import CustomerLeadProfile
            full_name = (request.POST.get('full_name') or '').strip()
            email = (request.POST.get('email') or '').strip()
            phone = (request.POST.get('phone_number') or '').strip()
            notes = (request.POST.get('notes') or '').strip()
            qty = max(1, int(request.POST.get('requested_quantity') or 1))
            if full_name and (email or phone):
                CustomerLeadProfile.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    full_name=full_name,
                    email=email or 'lead@gronexo.in',
                    phone_number=phone,
                    requested_quantity=qty,
                    notes=notes,
                    source='Guest Home Quick Lead',
                )
                messages.success(request, 'Thank you! Your requirement has been received. Our team will contact you shortly.')
            else:
                messages.error(request, 'Please enter your name and email or phone number.')
        except Exception as exc:
            messages.error(request, f'Could not submit requirement: {exc}')
        return redirect('users:guest_home')

    catalogues = []
    providers = []
    categories = []
    active_campaigns = []
    active_coupons = []
    q = request.GET.get('q', '').strip()
    cat_id = request.GET.get('category', '').strip()
    channel = request.GET.get('channel', 'all').strip().lower()
    sort_by = request.GET.get('sort', 'newest').strip().lower()
    pincode = request.GET.get('pincode', '').strip() or None
    district = request.GET.get('district', '').strip() or None
    state = request.GET.get('state', '').strip() or None

    try:
        from apps.catalogs.categories.models.category_profile import CategoryProfile
        from apps.catalogs.core_catalogs.services.delivery_coverage_service import CatalogueDeliveryCoverageService

        populated_cat_ids = (
            SuperuserPortalSelector.get_guest_catalogues("")
            .exclude(category_id__isnull=True)
            .values_list("category_id", flat=True)
            .distinct()
        )
        categories = list(
            CategoryProfile.objects.filter(is_active=True, id__in=populated_cat_ids).order_by("name")[:20]
        ) or list(CategoryProfile.objects.filter(is_active=True).order_by("name")[:14])
        qs = SuperuserPortalSelector.get_guest_catalogues(q).prefetch_related('medias', 'pricing_tiers')
        if cat_id.isdigit():
            qs = qs.filter(category_id=int(cat_id))
        if channel in ('b2b', 'b2c'):
            qs = qs.filter(trade_channel=channel)
        if any([pincode, district, state]):
            qs = CatalogueDeliveryCoverageService.filter_deliverable_catalogues(
                qs, pincode=pincode, district=district, state=state
            )
        if sort_by == 'price_low':
            qs = qs.order_by('base_price', '-id')
        elif sort_by == 'price_high':
            qs = qs.order_by('-base_price', '-id')
        else:
            qs = qs.order_by('-id')

        for c in qs[:24]:
            c.primary_media = c.medias.filter(is_primary=True).first() or c.medias.first()
            if c.mrp_price and c.base_price and c.mrp_price > c.base_price:
                c.discount_pct = int(((c.mrp_price - c.base_price) / c.mrp_price) * 100)
            else:
                c.discount_pct = 0
            catalogues.append(c)
    except Exception:
        pass

    try:
        raw_providers = list(SuperuserPortalSelector.get_guest_providers(12))
        seen_titles = set()
        providers = []
        for p in raw_providers:
            key = (getattr(p, 'skill_title', None) or getattr(p, 'business_name', None) or getattr(p, 'title', None) or getattr(p, 'name', None) or str(p.pk)).strip().lower()
            if key not in seen_titles:
                seen_titles.add(key)
                providers.append(p)
            if len(providers) >= 6:
                break
    except Exception:
        pass

    try:
        from apps.marketing_leads.ads_campaigns.models.campaign_profile import AdsCampaignProfile
        from apps.marketing_leads.coupons_discounts.models.coupon_profile import CouponDiscountProfile
        from django.db.models import Case, IntegerField, Value, When
        active_campaigns = list(
            AdsCampaignProfile.objects.filter(is_active=True).annotate(
                slot_order=Case(
                    When(campaign_type__in=['banner', 'social_media'], then=Value(0)),
                    When(campaign_type='sponsored_catalogue', then=Value(1)),
                    When(campaign_type='sponsored_service', then=Value(2)),
                    default=Value(3),
                    output_field=IntegerField(),
                )
            ).order_by('slot_order', '-id')[:4]
        )
        active_coupons = list(CouponDiscountProfile.objects.filter(is_active=True).order_by('-id')[:4])
    except Exception:
        pass

    return render(request, 'superusers/guest_home.html', {
        'catalogues': catalogues,
        'providers': providers,
        'categories': categories,
        'active_campaigns': active_campaigns,
        'active_coupons': active_coupons,
        'filters': {
            'q': q,
            'category': cat_id,
            'channel': channel,
            'sort': sort_by,
            'pincode': pincode or '',
        },
    })


@login_required
@transaction.atomic
def in_account_register_view(request):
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


def guest_services_view(request):
    if request.method == 'POST' and request.POST.get('action') == 'post_buy_requirement':
        title = (request.POST.get('title') or '').strip()
        desc = (request.POST.get('description') or '').strip()
        pincode = (request.POST.get('pincode') or '').strip()
        urgency = (request.POST.get('urgency') or 'Within 1 Week').strip()
        budget_raw = (request.POST.get('budget') or '').strip()
        cat_id = (request.POST.get('category') or '').strip()
        try:
            if request.user.is_authenticated:
                from apps.professional_network.models.service_request import ServiceRequest
                ServiceRequest.objects.create(
                    client=request.user,
                    category_id=int(cat_id) if cat_id.isdigit() else None,
                    title=title or 'Service Requirement',
                    description=desc,
                    pincode=pincode,
                    urgency=urgency,
                    budget=budget_raw if budget_raw else None,
                )
            else:
                from apps.marketing_leads.customer_leads.models.lead_profile import CustomerLeadProfile
                CustomerLeadProfile.objects.create(
                    full_name=(request.POST.get('full_name') or 'Guest Buyer').strip(),
                    email=(request.POST.get('email') or 'buyer@gronexo.in').strip(),
                    phone_number=(request.POST.get('phone_number') or '').strip(),
                    notes=f"[{title}] Pincode: {pincode} | Urgency: {urgency} | Budget: {budget_raw} | {desc}",
                    source='Service BuyLead',
                )
            messages.success(request, 'Your Buy Requirement is live! Verified service providers will send you custom quotes.')
        except Exception as exc:
            messages.error(request, f'Could not post requirement: {exc}')
        return redirect('users:guest_services')

    q = request.GET.get('q', '').strip()
    cat_id = request.GET.get('category', '').strip()
    verified_only = request.GET.get('verified') == '1'
    online_only = request.GET.get('online') == '1'
    pincode = request.GET.get('pincode', '').strip() or None

    providers = []
    service_categories = []
    active_campaigns = []
    open_buyleads_count = 0

    try:
        from apps.common.location_service import LocationCoverageService
        from apps.professional_network.models.service_request import ServiceRequest
        from apps.professional_network.profiles.models.skill_profile import ProfessionalProfile
        from apps.professional_network.service_categries.models.service_categries_model import ServiceCategory

        service_categories = list(ServiceCategory.objects.all().order_by('name')[:30])
        open_buyleads_count = ServiceRequest.objects.filter(status='PENDING').count()
        qs = ProfessionalProfile.objects.filter(approval_status='approved').select_related(
            'service_category', 'user', 'availability'
        ).prefetch_related('galleries')
        if q:
            qs = qs.filter(Q(skill_title__icontains=q) | Q(description__icontains=q) | Q(city__icontains=q))
        if cat_id.isdigit():
            qs = qs.filter(service_category_id=int(cat_id))
        if verified_only:
            qs = qs.filter(is_verified=True)
        if online_only:
            qs = qs.filter(delivery_scope='online')

        for prof in qs.order_by('-is_verified', '-created_at')[:30]:
            if pincode and not LocationCoverageService.is_location_covered(
                scope=prof.delivery_scope, locations=prof.delivery_locations, pincode=pincode
            ):
                continue
            providers.append(prof)
    except Exception:
        pass

    try:
        from apps.marketing_leads.ads_campaigns.models.campaign_profile import AdsCampaignProfile
        active_campaigns = list(
            AdsCampaignProfile.objects.filter(is_active=True, campaign_type='sponsored_service').order_by('-id')[:2]
        )
    except Exception:
        pass

    return render(request, 'superusers/guest_services.html', {
        'providers': providers,
        'service_categories': service_categories,
        'active_campaigns': active_campaigns,
        'open_buyleads_count': open_buyleads_count,
        'filters': {
            'q': q,
            'category': cat_id,
            'verified': verified_only,
            'online': online_only,
            'pincode': pincode or '',
        },
    })
