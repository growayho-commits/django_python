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
        "key": "purchases",
        "icon": "fa-cart-flatbed",
        "color": "emerald",
        "status": "Active",
        "desc": "PO, Vendor Bills, Debit Notes & Online Orders",
        "url": "/api/v1/purchases/portal/",
        "sub_apps": [
            {"title": "All Purchases", "url": "/api/v1/purchases/portal/"},
            {"title": "Purchase Orders (PO)", "url": "/api/v1/purchases/portal/?doc=po"},
            {"title": "Vendor Bills", "url": "/api/v1/purchases/portal/?doc=bill"},
            {"title": "Debit Notes", "url": "/api/v1/purchases/portal/?doc=debit_note"},
        ],
    }


def _standalone_manufacturing_module():
    return {
        "name": "Manufacturing",
        "key": "manufacturing",
        "icon": "fa-industry",
        "color": "amber",
        "status": "Active",
        "desc": "BOM Master & Job Work Out / In",
        "url": "/api/v1/manufacturing/portal/",
        "sub_apps": [
            {"title": "BOM Master", "url": "/api/v1/manufacturing/portal/"},
            {"title": "Job Work Out", "url": "/api/v1/manufacturing/portal/?tab=job_out"},
            {"title": "Job Work In", "url": "/api/v1/manufacturing/portal/?tab=job_in"},
        ],
    }


_SERVICE_DESK_SUB_APPS = [
    {"title": "Installations", "url": "/api/v1/professional_network/portal/desk/?type=INSTALLATION"},
    {"title": "AMC Contracts", "url": "/api/v1/professional_network/portal/desk/?type=AMC"},
    {"title": "Call Register", "url": "/api/v1/professional_network/portal/desk/?type=CALL"},
    {"title": "Visit Reports", "url": "/api/v1/professional_network/portal/desk/?type=REPORT"},
]

def _with_sub_apps(base_module, extra_apps, keep_order=False):
    mod = dict(base_module)
    combined = list(base_module["sub_apps"]) + extra_apps
    mod["sub_apps"] = combined if keep_order else sorted(combined, key=lambda x: x["title"])
    return mod


_FINANCES_SUB_APPS = [
    {"title": "Price Quotes", "url": "/api/v1/finances/portal/sales/?type=QUOTE"},
    {"title": "Sales Orders", "url": "/api/v1/finances/portal/sales/?type=SALES_ORDER"},
    {"title": "Delivery Challan", "url": "/api/v1/finances/portal/sales/?type=DC"},
    {"title": "Sales Bills", "url": "/api/v1/finances/portal/sales/?type=INVOICE"},
    {"title": "Credit Notes", "url": "/api/v1/finances/portal/sales/?type=CREDIT_NOTE"},
    {"title": "POS & Khata", "url": "/api/v1/users/sellers/pos-khata/"},
    {"title": "Bank Accounts", "url": "/api/v1/finances/portal/bank-accounts/"},
    {"title": "Account Reports", "url": "/api/v1/finances/portal/accounting/"},
    {"title": "Payout Ledger", "url": "/api/v1/finances/portal/payouts/"},
    {"title": "Escrow Balance", "url": "/api/v1/finances/portal/escrow/"},
    {"title": "Loyalty Wallet", "url": "/api/v1/finances/portal/wallet/"},
    {"title": "Sender Settings", "url": "/api/v1/finances/portal/sender-settings/"},
]

def build_enterprise_modules(user, current_role: str) -> list[dict]:
    common_user_sub_apps = get_common_user_sub_apps()
    base = get_base_modules()
    enterprise_modules = []

    if current_role == "superuser":
        users_sub_apps = list(get_common_user_sub_apps(is_superuser=True)) + [{"title": "Manage Roles", "url": "/api/v1/users/superusers/manage-roles/"}]
        enterprise_modules = [
            base["catalogs"], base["support"], _with_sub_apps(base["finances"], _FINANCES_SUB_APPS, keep_order=True), base["logistics"],
            base["marketing"], _with_sub_apps(base["professional"], _SERVICE_DESK_SUB_APPS, keep_order=True), _standalone_purchases_module(), _standalone_manufacturing_module(), _with_sub_apps(base["systems"], [{"title": "Plugin Manager (80/20 Slots)", "url": "/api/v1/systems/plugins/"}]),
            build_users_module(
                "Full Control", "Restricted", "Governance Hub, Tree, Role Requests & Profile",
                "/api/v1/users/superusers/network-tree/", users_sub_apps,
            ),
        ]

    elif current_role == "executive":
        activities = get_executive_activities(user)
        users_sub_apps = common_user_sub_apps + [
            {"title": "Executive Dashboard", "url": "/api/v1/users/executives/dashboard/"},
        ]
        if "merchants" in activities or "merchant" in activities:
            users_sub_apps.append({"title": "Merchants Portal", "url": "/api/v1/users/merchants/overview/"})
        if "marketing_leads" in activities:
            users_sub_apps.append({"title": "Sellers Portal", "url": "/api/v1/users/sellers/overview/"})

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
                enterprise_modules.append(base[mod_key])

    elif current_role == "seller":
        users_sub_apps = common_user_sub_apps + [
            {"title": "Seller Overview", "url": "/api/v1/users/sellers/overview/"},
            {"title": "Seller Profile", "url": "/api/v1/users/sellers/profile/"},
        ]
        seller_catalog_module = dict(base["catalogs"])
        seller_catalog_module["sub_apps"] = sorted([
            {"title": "B2B Merchant Catalogues (Buy)", "url": "/api/v1/catalogs/core_catalogs/marketplace/?channel=b2b"},
            {"title": "Bundles & Kits", "url": "/api/v1/catalogs/core_catalogs/bundles/"},
            {"title": "Catalogue Marketplace", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
            {"title": "Catalogue Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
            {"title": "Catalogue Workspace (Manage)", "url": "/api/v1/catalogs/core_catalogs/workspace/"},
            {"title": "Categories", "url": "/api/v1/catalogs/core_catalogs/categories/"},
        ], key=lambda x: x["title"])
        seller_finances_module = _with_sub_apps(base["finances"], _FINANCES_SUB_APPS, keep_order=True)
        seller_professional_module = _with_sub_apps(base["professional"], _SERVICE_DESK_SUB_APPS, keep_order=True) if is_plugin_enabled(user, "service_desk") else base["professional"]
        enterprise_modules = [
            seller_catalog_module, _standalone_purchases_module(), *([_standalone_manufacturing_module()] if is_plugin_enabled(user, "manufacturing") else []), base["support"], seller_finances_module, base["logistics"],
            base["marketing"], seller_professional_module,
            build_users_module(
                "Seller", "Active", "Profile, Network Tree & Seller Portal",
                "/api/v1/users/sellers/overview/", users_sub_apps,
            ),
        ]

    elif current_role == "merchant":
        users_sub_apps = common_user_sub_apps + [
            {"title": "Merchant Overview", "url": "/api/v1/users/merchants/overview/"},
            {"title": "Merchant Profile", "url": "/api/v1/users/merchants/profile/"},
        ]
        merchant_catalog_module = dict(base["catalogs"])
        merchant_catalog_module["sub_apps"] = sorted([
            {"title": "Bundles & Kits", "url": "/api/v1/catalogs/core_catalogs/bundles/"},
            {"title": "Catalogue Marketplace (Buy)", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
            {"title": "Catalogue Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
            {"title": "Catalogue Workspace (Manage)", "url": "/api/v1/catalogs/core_catalogs/workspace/"},
            {"title": "Categories", "url": "/api/v1/catalogs/core_catalogs/categories/"},
        ], key=lambda x: x["title"])
        enterprise_modules = [
            merchant_catalog_module, _standalone_purchases_module(), *([_standalone_manufacturing_module()] if is_plugin_enabled(user, "manufacturing") else []), base["support"], _with_sub_apps(base["finances"], _FINANCES_SUB_APPS, keep_order=True), base["logistics"],
            base["marketing"], base["professional"],
            build_users_module(
                "Merchant", "Active", "Profile, Network Tree & Merchant Portal",
                "/api/v1/users/merchants/overview/", users_sub_apps,
            ),
        ]

    else:  # member
        users_sub_apps = common_user_sub_apps + [
            {"title": "Member Dashboard", "url": "/api/v1/users/members/dashboard/"},
            {"title": "Member Profile", "url": "/api/v1/users/members/profile/"},
        ]
        enterprise_modules = get_member_specific_modules() + [
            base["support"], base["professional"],
            build_users_module(
                "Member", "Active", "Profile, Referral Tree & Role Upgrade",
                "/api/v1/users/members/dashboard/", users_sub_apps,
            ),
        ]

    return sorted(enterprise_modules, key=lambda x: x["name"])
