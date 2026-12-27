from apps.users.sellers.selectors.portal_selectors import SellerPortalSelector
from apps.users.sellers.services.portal_services import SellerPortalService
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.catalogs.categories.models.category_profile import CategoryProfile
from apps.catalogs.core_catalogs.models.core_catalog_models import CoreCatalogProfile
from apps.catalogs.inventories.models.inventory_profile import InventoryProfile


@login_required
def overview_view(request):
    products_qs = SellerPortalSelector.get_owner_catalogues(request.user)
    inventories_qs = SellerPortalSelector.get_owner_inventories(request.user)

    total_products = products_qs.filter(is_active=True).count()
    low_stock_count = sum(1 for inv in inventories_qs if inv.is_low_stock or inv.stock_quantity <= 0)

    from apps.finances.services.overview_insights_service import get_hybrid_overview_insights
    insights = get_hybrid_overview_insights(request.user)
    return render(request, 'sellers/overview.html', {
        'insights': insights,
        'active_tab': 'overview',
        'total_products': total_products,
        'low_stock_count': low_stock_count,
    })


@login_required
def products_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        category_id = request.POST.get('category_id') or None
        base_price = request.POST.get('base_price') or 0
        unit = request.POST.get('unit') or 'unit'
        description = request.POST.get('description', '').strip()

        if name:
            SellerPortalService.create_catalogue(request.user, category_id, name, base_price, unit, description)
            messages.success(request, 'Product added to your catalog.')
            return redirect('users:sellers:products')
        messages.error(request, 'Product name is required.')

    products = SellerPortalSelector.get_owner_catalogues_with_category(request.user)
    categories = SellerPortalSelector.get_active_categories()

    return render(request, 'sellers/products.html', {
        'active_tab': 'products',
        'products': products,
        'categories': categories,
        'unit_choices': CoreCatalogProfile.UnitChoices.choices,
    })


@login_required
def inventory_view(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        sku = request.POST.get('sku', '').strip()
        stock_quantity = int(request.POST.get('stock_quantity') or 0)
        low_stock_threshold = int(request.POST.get('low_stock_threshold') or 5)
        warehouse_location = request.POST.get('warehouse_location', '').strip()

        if product_id and sku:
            SellerPortalService.upsert_inventory(request.user, product_id, sku, stock_quantity, low_stock_threshold, warehouse_location)
            messages.success(request, f'Inventory updated for SKU {sku}.')
            return redirect('users:sellers:inventory')
        messages.error(request, 'Product and SKU are required.')

    products = SellerPortalSelector.get_owner_catalogues_ordered(request.user)
    inventories = SellerPortalSelector.get_owner_inventories_detailed(request.user)

    return render(request, 'sellers/inventory.html', {
        'active_tab': 'inventory',
        'products': products,
        'inventories': inventories,
    })


@login_required
def orders_view(request):
    return redirect('marketing_leads:orders:my_orders')


@login_required
def payouts_view(request):
    return redirect('/api/v1/finances/portal/payouts/')


@login_required
def support_view(request):
    return redirect('/api/v1/customer_supports/portal/')


@login_required
def profile_view(request):
    return render(request, 'sellers/profile.html', {'active_tab': 'profile'})