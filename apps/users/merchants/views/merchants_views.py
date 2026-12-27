from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render


@login_required
def overview_view(request):
    from apps.finances.services.overview_insights_service import get_role_area_insights
    _brx_ov = get_role_area_insights(request.user, "merchant")
    return render(request, 'merchants/overview.html', {"insights": _brx_ov, 'active_tab': 'overview'})


@login_required
def catalogs_view(request):
    return redirect('catalogs:core_catalogs:catalogue_workspace')


@login_required
def bundles_view(request):
    return redirect('catalogs:core_catalogs:manage_bundles')


@login_required
def orders_view(request):
    return redirect('marketing_leads:orders:my_orders')


@login_required
def logistics_view(request):
    return redirect('logistics:logistics_dashboard')


@login_required
def finances_view(request):
    return redirect('finances:gst_invoices')


@login_required
def profile_view(request):
    return render(request, 'merchants/profile.html', {'active_tab': 'profile'})
