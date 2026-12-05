from apps.users.superusers.selectors.navigation_selectors import get_executive_activities
from apps.users.superusers.services.menu_registry import (
    build_users_module,
    get_base_modules,
    get_common_user_sub_apps,
    get_executive_marketplace_module,
    get_member_specific_modules,
)


def build_enterprise_modules(user, current_role: str) -> list[dict]:
    common_user_sub_apps = get_common_user_sub_apps()
    base = get_base_modules()
    enterprise_modules = []

    if current_role == "superuser":
        users_sub_apps = get_common_user_sub_apps(is_superuser=True)
        enterprise_modules = [
            base["catalogs"], base["support"], base["finances"], base["logistics"],
            base["marketing"], base["professional"], base["systems"],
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
        seller_finances_module = dict(base["finances"])
        seller_finances_module["sub_apps"] = sorted(
            list(base["finances"]["sub_apps"]) + [
                {"title": "Smart POS & Khata", "url": "/api/v1/users/sellers/pos-khata/"},
                {"title": "BOM ERP & GST Filing", "url": "/api/v1/users/sellers/bom-gst/"},
            ],
            key=lambda x: x["title"],
        )
        seller_logistics_module = dict(base["logistics"])
        seller_logistics_module["sub_apps"] = sorted(
            list(base["logistics"]["sub_apps"]) + [
                {"title": "Purchase, Job-Card & Dropship", "url": "/api/v1/users/sellers/erp-toolkit/"},
            ],
            key=lambda x: x["title"],
        )
        seller_addons_module = {
            "id": "subSellerAddons",
            "name": "Seller ERP & POS Add-ons",
            "short_name": "POS & ERP",
            "icon": "fa-cash-register",
            "color": "amber",
            "sub_apps": sorted([
                {"title": "Smart POS & Khata", "url": "/api/v1/users/sellers/pos-khata/"},
                {"title": "BOM ERP & GST Filing", "url": "/api/v1/users/sellers/bom-gst/"},
                {"title": "Purchase, Job-Card & Dropship", "url": "/api/v1/users/sellers/erp-toolkit/"},
            ], key=lambda x: x["title"]),
        }
        enterprise_modules = [
            seller_catalog_module, seller_addons_module, base["support"], seller_finances_module, seller_logistics_module,
            base["marketing"], base["professional"],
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
            merchant_catalog_module, base["support"], base["finances"], base["logistics"],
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
