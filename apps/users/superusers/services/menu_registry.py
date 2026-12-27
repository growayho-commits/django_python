def get_common_user_sub_apps(is_superuser: bool = False) -> list[dict]:
    items = [
        {"title": "My Profile", "url": "/api/v1/users/superusers/common-profile/"},
        {
            "title": "User Tree" if is_superuser else "Referral Tree",
            "url": "/api/v1/users/superusers/network-tree/",
        },
        {"title": "Add User", "url": "/api/v1/users/superusers/in-account-register/"},
    ]
    if not is_superuser:
        items.append({"title": "Upgrade Role", "url": "/api/v1/users/superusers/role-request/submit/"})
    return items


def get_base_modules() -> dict[str, dict]:
    return {
        "catalogs": {
            "id": "subCatalogs",
            "name": "Products",
            "short_name": "Products",
            "icon": "fa-boxes-stacked",
            "color": "indigo",
            "badge": "Portal",
            "status": "Synced",
            "description": "Find Products, My Products, Categories & Bundles",
            "main_url": "/api/v1/catalogs/core_catalogs/workspace/",
            "sub_apps": [
                {"title": "Find Products", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
                {"title": "My Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
                {"title": "My Products", "url": "/api/v1/catalogs/core_catalogs/workspace/"},
                {"title": "Categories", "url": "/api/v1/catalogs/core_catalogs/categories/"},
                {"title": "Bundles & Kits", "url": "/api/v1/catalogs/core_catalogs/bundles/"},
            ],
        },
        "support": {
            "id": "subSupport",
            "name": "Supports",
            "short_name": "Supports",
            "icon": "fa-headset",
            "color": "sky",
            "badge": "Help Desk",
            "status": "Active",
            "description": "FAQs, Tickets, Live Chats & Return/Refund Approvals",
            "main_url": "/api/v1/customer_supports/portal/",
            "sub_apps": [
                {"title": "Help Center", "url": "/api/v1/customer_supports/portal/"},
                {"title": "Live Chat", "url": "#open-support"},
            ],
        },
        "finances": {
            "id": "subFinances",
            "name": "Billing & Accounts",
            "short_name": "Accounts",
            "icon": "fa-wallet",
            "color": "emerald",
            "badge": "Bills & GST",
            "status": "Secured",
            "description": "Parties, Quotes, Orders, DCs, Sales Bills, POS, Banks & Accounts",
            "main_url": "/api/v1/finances/portal/sales/?type=INVOICE",
            "sub_apps": [
                {"title": "Party Master", "url": "/api/v1/finances/portal/parties/"},
            ],
        },
        "logistics": {
            "id": "subLogistics",
            "name": "Logistics",
            "short_name": "Logistics",
            "icon": "fa-truck-fast",
            "color": "purple",
            "badge": "Tracking",
            "status": "Live",
            "description": "Shipments, Live Tracking, Transfers & Returns",
            "main_url": "/api/v1/logistics/portal/",
            "sub_apps": [
                {"title": "Live Shipments", "url": "/api/v1/logistics/portal/"},
                {"title": "Stock Transfers", "url": "/api/v1/logistics/portal/transfers/"},
                {"title": "Return Pickups", "url": "/api/v1/logistics/portal/returns/"},
            ],
        },
        "marketing": {
            "id": "subMarketing",
            "name": "Orders & Offers",
            "short_name": "Orders",
            "icon": "fa-bullhorn",
            "color": "amber",
            "badge": "B2B & B2C",
            "status": "Running",
            "description": "Cart, Checkout, Orders, B2B RFQ, Coupons & Alerts",
            "main_url": "/api/v1/marketing_leads/orders/my-orders/",
            "sub_apps": [
                {"title": "Customer Leads", "url": "/api/v1/marketing_leads/customer_leads/portal/"},
                {"title": "My Orders", "url": "/api/v1/marketing_leads/orders/my-orders/"},
                {"title": "My Cart", "url": "/api/v1/marketing_leads/carts/my-cart/"},
                {"title": "Checkout", "url": "/api/v1/marketing_leads/checkout_flows/portal/"},
                {"title": "Coupons & Offers", "url": "/api/v1/marketing_leads/coupons_discounts/portal/"},
                {"title": "Push Alerts", "url": "/api/v1/marketing_leads/push_notifications/portal/"},
            ],
        },
        "professional": {
            "id": "subProfessional",
            "name": "Services",
            "short_name": "Services",
            "icon": "fa-user-tie",
            "color": "blue",
            "badge": "Services",
            "status": "Active",
            "description": "Brovex Service Directory & Provider Workspace",
            "main_url": "/api/v1/professional_network/portal/",
            "sub_apps": sorted([
                {"title": "My Services", "url": "/api/v1/professional_network/portal/workspace/"},
                {"title": "Find Services", "url": "/api/v1/professional_network/portal/"},
            ], key=lambda x: x["title"]),
        },
        "systems": {
            "id": "subSystems",
            "name": "Systems",
            "short_name": "Systems",
            "icon": "fa-server",
            "color": "teal",
            "badge": "AI & Audit",
            "status": "Healthy",
            "description": "Analytics, Demand Forecast, AI Copilot & External Sync",
            "main_url": "/api/v1/systems/portal/",
            "sub_apps": [
                {"title": "System Hub", "url": "/api/v1/systems/portal/"},
            ],
        },
    }


def build_users_module(badge: str, status: str, description: str, main_url: str, sub_apps: list[dict]) -> dict:
    return {
        "id": "subUsers",
        "name": "Users & Roles",
        "short_name": "Users",
        "icon": "fa-users-gear",
        "color": "rose",
        "badge": badge,
        "status": status,
        "description": description,
        "main_url": main_url,
        "sub_apps": sub_apps,
    }


def get_executive_marketplace_module() -> dict:
    return {
        "id": "subMarketplace",
        "name": "Marketplace",
        "short_name": "Marketplace",
        "icon": "fa-store",
        "color": "amber",
        "badge": "Buyer",
        "status": "Active",
        "description": "Browse & Purchase Approved Catalogues",
        "main_url": "/api/v1/catalogs/core_catalogs/marketplace/",
        "sub_apps": [
            {"title": "Find Products", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
            {"title": "My Cart", "url": "/api/v1/marketing_leads/carts/my-cart/"},
            {"title": "My Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
        ],
    }


def get_member_specific_modules() -> list[dict]:
    return [
        {
            "id": "subCatalogs",
            "name": "Products",
            "short_name": "Catalogs",
            "icon": "fa-boxes-stacked",
            "color": "indigo",
            "badge": "Browse",
            "status": "Active",
            "description": "Browse Marketplace Catalogues & Wishlists",
            "main_url": "/api/v1/catalogs/core_catalogs/marketplace/",
            "sub_apps": [
                {"title": "Find Products", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
                {"title": "My Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
            ],
        },
        {
            "id": "subOrders",
            "name": "Orders & Offers",
            "short_name": "Orders",
            "icon": "fa-cart-shopping",
            "color": "amber",
            "badge": "Buyer",
            "status": "Active",
            "description": "Cart, Checkout, Orders & Notifications",
            "main_url": "/api/v1/marketing_leads/orders/my-orders/",
            "sub_apps": [
                {"title": "Customer Leads", "url": "/api/v1/marketing_leads/customer_leads/portal/"},
                {"title": "Checkout", "url": "/api/v1/marketing_leads/checkout_flows/portal/"},
                {"title": "My Cart", "url": "/api/v1/marketing_leads/carts/my-cart/"},
                {"title": "My Orders", "url": "/api/v1/marketing_leads/orders/my-orders/"},
                {"title": "Push Alerts", "url": "/api/v1/marketing_leads/push_notifications/portal/"},
            ],
        },
    ]
