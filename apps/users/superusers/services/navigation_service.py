from apps.common.plugins import is_plugin_enabled
from apps.users.superusers.selectors.navigation_selectors import get_executive_activities
from apps.users.superusers.services.menu_registry import (
    build_users_module,
    get_base_modules,
    get_common_user_sub_apps,
    get_executive_marketplace_module,
    get_member_specific_modules,
)



def _standalone_purchases_module():
    return {
        "name": "Purchases",
        "short_name": "Purchases",
        "key": "purchases",
        "icon": "fa-cart-flatbed",
        "color": "emerald",
        "status": "Active",
        "desc": "Buy Cart, Place Order, My Orders, PO, Vendor Bills & Debit Notes",
        "url": "/api/v1/purchases/portal/",
        "sub_apps": [
            {"title": "Buy Cart", "url": "/api/v1/marketing_leads/carts/my-cart/"},
            {"title": "Place Order", "url": "/api/v1/marketing_leads/checkout_flows/portal/"},
            {"title": "My Orders", "url": "/api/v1/marketing_leads/orders/my-orders/?scope=bought"},
            {"title": "Purchase Orders", "url": "/api/v1/purchases/portal/?doc=po"},
            {"title": "Vendor Bills", "url": "/api/v1/purchases/portal/?doc=bill"},
            {"title": "Expenses", "url": "/api/v1/finances/portal/erp/?tab=purchase"},
            {"title": "Debit Notes", "url": "/api/v1/purchases/portal/?doc=debit_note"},
        ],
    }


def _standalone_manufacturing_module():
    return {
        "name": "Productions",
        "short_name": "Productions",
        "key": "manufacturing",
        "icon": "fa-industry",
        "color": "amber",
        "status": "Active",
        "desc": "BOM Master & Job Work Out / In",
        "url": "/api/v1/manufacturing/portal/",
        "sub_apps": [
            {"title": "BOM Master", "url": "/api/v1/manufacturing/portal/bom/"},
            {"title": "Job Work Out", "url": "/api/v1/manufacturing/portal/job-out/"},
            {"title": "Job Work In", "url": "/api/v1/manufacturing/portal/job-in/"},
        ],
    }


_SERVICE_DESK_SUB_APPS = [
    {"title": "Call Register", "url": "/api/v1/professional_network/portal/desk/calls/"},
    {"title": "Installations", "url": "/api/v1/professional_network/portal/desk/installations/"},
    {"title": "AMC Contracts", "url": "/api/v1/professional_network/portal/desk/amc/"},
    {"title": "Visit Reports", "url": "/api/v1/professional_network/portal/desk/reports/"},
]

def _with_sub_apps(base_module, extra_apps, keep_order=False):
    mod = dict(base_module)
    combined = list(base_module["sub_apps"]) + extra_apps
    mod["sub_apps"] = combined if keep_order else sorted(combined, key=lambda x: x["title"])
    return mod


def _standalone_sales_module():
    return {
        "id": "subSales",
        "name": "Sales",
        "short_name": "Sales",
        "key": "sales",
        "icon": "fa-file-invoice-dollar",
        "color": "indigo",
        "badge": "Billing",
        "status": "Active",
        "desc": "Parties, Price Quotes, Sales Orders, DCs, Sales Bills, Credit Notes & POS",
        "description": "Parties, Price Quotes, Sales Orders, DCs, Sales Bills, Credit Notes & POS",
        "url": "/api/v1/finances/portal/sales/?type=INVOICE",
        "main_url": "/api/v1/finances/portal/sales/?type=INVOICE",
        "sub_apps": [
            {"title": "Party Master", "url": "/api/v1/finances/portal/parties/"},
            {"title": "Price Quotes", "url": "/api/v1/finances/portal/sales/?type=QUOTE"},
            {"title": "Sales Orders", "url": "/api/v1/finances/portal/sales/?type=SALES_ORDER"},
            {"title": "Delivery Challan", "url": "/api/v1/finances/portal/sales/?type=DC"},
            {"title": "Sales Bills", "url": "/api/v1/finances/portal/sales/?type=INVOICE"},
            {"title": "Credit Notes", "url": "/api/v1/finances/portal/sales/?type=CREDIT_NOTE"},
            {"title": "POS & Khata", "url": "/api/v1/users/sellers/pos-khata/"},
        ],
    }


_FINANCES_SUB_APPS = [
    {"title": "Payments", "url": "/api/v1/finances/portal/erp/?tab=bank"},
    {"title": "Recurring Bills", "url": "/api/v1/finances/portal/erp/?tab=bank#recurring"},
    {"title": "Bank Accounts", "url": "/api/v1/finances/portal/bank-accounts/"},
    {"title": "Payout Ledger", "url": "/api/v1/finances/portal/payouts/"},
    {"title": "Escrow Balance", "url": "/api/v1/finances/portal/escrow/"},
    {"title": "Loyalty Wallet", "url": "/api/v1/finances/portal/wallet/"},
    {"title": "GST (GSTR-1/3B)", "url": "/api/v1/finances/portal/erp/?tab=reports"},
    {"title": "Account Reports", "url": "/api/v1/finances/portal/accounting/"},
    {"title": "Sender Settings", "url": "/api/v1/finances/portal/sender-settings/"},
]

def build_enterprise_modules(user, current_role: str) -> list[dict]:
    common_user_sub_apps = get_common_user_sub_apps()
    base = get_base_modules()
    enterprise_modules = []

    if current_role == "superuser":
        users_sub_apps = list(get_common_user_sub_apps(is_superuser=True)) + [{"title": "Manage Roles", "url": "/api/v1/users/superusers/manage-roles/"}]
        enterprise_modules = [
            base["catalogs"], base["support"], _standalone_sales_module(), _with_sub_apps(base["finances"], _FINANCES_SUB_APPS, keep_order=True), base["logistics"],
            base["marketing"], _with_sub_apps(base["professional"], _SERVICE_DESK_SUB_APPS, keep_order=True), _standalone_purchases_module(), _standalone_manufacturing_module(), _with_sub_apps(base["systems"], [{"title": "Add-On Plugins", "url": "/api/v1/systems/plugins/"}]),
            build_users_module(
                "Full Control", "Restricted", "Governance Hub, Tree, Role Requests & Profile",
                "/api/v1/users/superusers/network-tree/", users_sub_apps,
            ),
        ]

    elif current_role == "executive":
        activities = get_executive_activities(user)
        users_sub_apps = common_user_sub_apps + [
            {"title": "My Dashboard", "url": "/api/v1/users/executives/dashboard/"},
        ]
        if "merchants" in activities or "merchant" in activities:
            users_sub_apps.append({"title": "Merchants", "url": "/api/v1/users/merchants/overview/"})
        if "marketing_leads" in activities:
            users_sub_apps.append({"title": "Sellers", "url": "/api/v1/users/sellers/overview/"})

        enterprise_modules = [
            build_users_module(
                "Executive", "Active", "Profile, Network Tree & Assigned Portals",
                "/api/v1/users/executives/dashboard/", users_sub_apps,
            ),
            get_executive_marketplace_module(),
        ]
        activity_map = [
            ("catalogs", "catalogs"),
            ("customer_supports", "support"),
            ("finances", "finances"),
            ("logistics", "logistics"),
            ("marketing_leads", "marketing"),
            ("professional_network", "professional"),
            ("systems", "systems"),
        ]
        for act_key, mod_key in activity_map:
            if act_key in activities:
                if mod_key == "finances":
                    enterprise_modules.append(_standalone_sales_module())
                    enterprise_modules.append(_with_sub_apps(base["finances"], _FINANCES_SUB_APPS, keep_order=True))
                else:
                    enterprise_modules.append(base[mod_key])

    elif current_role == "seller":
        users_sub_apps = common_user_sub_apps + [
            {"title": "Seller Home", "url": "/api/v1/users/sellers/overview/"},
            {"title": "Seller Profile", "url": "/api/v1/users/sellers/profile/"},
        ]
        seller_catalog_module = dict(base["catalogs"])
        seller_catalog_module["sub_apps"] = [
            {"title": "Find Products", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
            {"title": "B2B Wholesale", "url": "/api/v1/catalogs/core_catalogs/marketplace/?channel=b2b"},
            {"title": "My Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
            {"title": "My Products", "url": "/api/v1/catalogs/core_catalogs/workspace/"},
            {"title": "Categories", "url": "/api/v1/catalogs/core_catalogs/categories/"},
            {"title": "Bundles & Kits", "url": "/api/v1/catalogs/core_catalogs/bundles/"},
        ]
        seller_finances_module = _with_sub_apps(base["finances"], _FINANCES_SUB_APPS, keep_order=True)
        seller_professional_module = _with_sub_apps(base["professional"], _SERVICE_DESK_SUB_APPS, keep_order=True) if is_plugin_enabled(user, "service_desk") else base["professional"]
        enterprise_modules = [
            seller_catalog_module, _standalone_purchases_module(), *([_standalone_manufacturing_module()] if is_plugin_enabled(user, "manufacturing") else []), base["support"], _standalone_sales_module(), seller_finances_module, base["logistics"],
            base["marketing"], seller_professional_module,
            build_users_module(
                "Seller", "Active", "Profile, Network Tree & Seller Portal",
                "/api/v1/users/sellers/overview/", users_sub_apps,
            ),
        ]

    elif current_role == "merchant":
        users_sub_apps = common_user_sub_apps + [
            {"title": "Merchant Home", "url": "/api/v1/users/merchants/overview/"},
            {"title": "Merchant Profile", "url": "/api/v1/users/merchants/profile/"},
        ]
        merchant_catalog_module = dict(base["catalogs"])
        merchant_catalog_module["sub_apps"] = [
            {"title": "Find Products", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
            {"title": "My Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
            {"title": "My Products", "url": "/api/v1/catalogs/core_catalogs/workspace/"},
            {"title": "Categories", "url": "/api/v1/catalogs/core_catalogs/categories/"},
            {"title": "Bundles & Kits", "url": "/api/v1/catalogs/core_catalogs/bundles/"},
        ]
        enterprise_modules = [
            merchant_catalog_module, _standalone_purchases_module(), *([_standalone_manufacturing_module()] if is_plugin_enabled(user, "manufacturing") else []), base["support"], _standalone_sales_module(), _with_sub_apps(base["finances"], _FINANCES_SUB_APPS, keep_order=True), base["logistics"],
            base["marketing"], (_with_sub_apps(base["professional"], _SERVICE_DESK_SUB_APPS, keep_order=True) if is_plugin_enabled(user, "service_desk") else base["professional"]),
            build_users_module(
                "Merchant", "Active", "Profile, Network Tree & Merchant Portal",
                "/api/v1/users/merchants/overview/", users_sub_apps,
            ),
        ]

    else:  # member
        users_sub_apps = common_user_sub_apps + [
            {"title": "Member Home", "url": "/api/v1/users/members/dashboard/"},
            {"title": "Member Profile", "url": "/api/v1/users/members/profile/"},
        ]
        enterprise_modules = get_member_specific_modules() + [
            base["support"], base["professional"],
            build_users_module(
                "Member", "Active", "Profile, Referral Tree & Role Upgrade",
                "/api/v1/users/members/dashboard/", users_sub_apps,
            ),
        ]

    workflow_order = {
        "Products": 1,
        "Marketplace": 1,
        "Purchases": 2,
        "Productions": 3,
        "Orders": 4,
        "Orders & Offers": 4,
        "Sales": 5,
        "Accounts": 6,
        "Billing & Accounts": 6,
        "Logistics": 7,
        "Services": 8,
        "Supports": 9,
        "Users & Roles": 10,
        "Systems": 11,
    }
    return sorted(enterprise_modules, key=lambda x: (workflow_order.get(x["name"], 99), x["name"]))
