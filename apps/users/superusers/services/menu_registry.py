def get_common_user_sub_apps(is_superuser: bool = False) -> list[dict]:
    items = [
        {"title": "Common Profile & Address", "url": "/api/v1/users/superusers/common-profile/"},
        {
            "title": "Governance & Hierarchy Hub" if is_superuser else "Network & Referral Tree",
            "url": "/api/v1/users/superusers/network-tree/",
        },
        {"title": "Register New User", "url": "/api/v1/users/superusers/in-account-register/"},
    ]
    if not is_superuser:
        items.append({"title": "Role Upgrade Request", "url": "/api/v1/users/superusers/role-request/submit/"})
    return items


def get_base_modules() -> dict[str, dict]:
    return {
        "catalogs": {
            "id": "subCatalogs",
            "name": "Catalogs & Supply",
            "short_name": "Catalogs",
            "icon": "fa-boxes-stacked",
            "color": "indigo",
            "badge": "Portal",
            "status": "Synced",
            "description": "Catalogues, Categories, Bundles, Pricing & Wishlist",
            "main_url": "/api/v1/catalogs/core_catalogs/workspace/",
            "sub_apps": sorted([
                {"title": "Bundles & Kits", "url": "/api/v1/catalogs/core_catalogs/bundles/"},
                {"title": "Catalogue Marketplace", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
                {"title": "Catalogue Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
                {"title": "Catalogue Workspace", "url": "/api/v1/catalogs/core_catalogs/workspace/"},
                {"title": "Categories", "url": "/api/v1/catalogs/core_catalogs/categories/"},
            ], key=lambda x: x["title"]),
        },
        "support": {
            "id": "subSupport",
            "name": "Customer Support",
            "short_name": "Support",
            "icon": "fa-headset",
            "color": "sky",
            "badge": "Help Desk",
            "status": "Active",
            "description": "FAQs, Tickets, Live Chats & Return/Refund Approvals",
            "main_url": "/api/v1/customer_supports/portal/",
            "sub_apps": [
                {"title": "Support & Resolution Center", "url": "/api/v1/customer_supports/portal/"},
            ],
        },
        "finances": {
            "id": "subFinances",
            "name": "Finances & Banking",
            "short_name": "Finances",
            "icon": "fa-wallet",
            "color": "emerald",
            "badge": "Escrow & GST",
            "status": "Secured",
            "description": "Escrow, Commission Split, Wallet & 3-Type GST Invoices",
            "main_url": "/api/v1/finances/portal/escrow/",
            "sub_apps": sorted([
                {"title": "Bank Accounts", "url": "/api/v1/finances/portal/bank-accounts/"},
                {"title": "Parties (Customer / Vendor)", "url": "/api/v1/finances/portal/parties/"},
                {"title": "Commissions & Payouts", "url": "/api/v1/finances/portal/payouts/"},
                {"title": "Escrow & Settlements", "url": "/api/v1/finances/portal/escrow/"},
                {"title": "In-House GST Invoices", "url": "/api/v1/finances/portal/gst-invoices/"},
                {"title": "Email & WhatsApp Settings", "url": "/api/v1/finances/portal/sender-settings/"},
                {"title": "Referral & Loyalty Wallet", "url": "/api/v1/finances/portal/wallet/"},
            ], key=lambda x: x["title"]),
        },
        "logistics": {
            "id": "subLogistics",
            "name": "Logistics & Supply",
            "short_name": "Logistics",
            "icon": "fa-truck-fast",
            "color": "purple",
            "badge": "Tracking",
            "status": "Live",
            "description": "Shipments, Live Tracking, Transfers & Returns",
            "main_url": "/api/v1/logistics/portal/",
            "sub_apps": sorted([
                {"title": "Return Pickups", "url": "/api/v1/logistics/portal/returns/"},
                {"title": "Shipments & Live Tracking", "url": "/api/v1/logistics/portal/"},
                {"title": "Warehouse Transfers", "url": "/api/v1/logistics/portal/transfers/"},
            ], key=lambda x: x["title"]),
        },
        "marketing": {
            "id": "subMarketing",
            "name": "Marketing & Orders",
            "short_name": "Orders",
            "icon": "fa-bullhorn",
            "color": "amber",
            "badge": "B2B & B2C",
            "status": "Running",
            "description": "Cart, Checkout, Orders, B2B RFQ, Coupons & Alerts",
            "main_url": "/api/v1/marketing_leads/orders/my-orders/",
            "sub_apps": sorted([
                {"title": "B2B RFQ & Customer Leads", "url": "/api/v1/marketing_leads/customer_leads/portal/"},
                {"title": "Checkout", "url": "/api/v1/marketing_leads/checkout_flows/portal/"},
                {"title": "Coupons & Discounts", "url": "/api/v1/marketing_leads/coupons_discounts/portal/"},
                {"title": "My Cart", "url": "/api/v1/marketing_leads/carts/my-cart/"},
                {"title": "Orders & Fulfillment", "url": "/api/v1/marketing_leads/orders/my-orders/"},
                {"title": "Push Notifications", "url": "/api/v1/marketing_leads/push_notifications/portal/"},
            ], key=lambda x: x["title"]),
        },
        "professional": {
            "id": "subProfessional",
            "name": "Professional Network",
            "short_name": "Professionals",
            "icon": "fa-user-tie",
            "color": "blue",
            "badge": "Services",
            "status": "Active",
            "description": "Brovex Service Directory & Provider Workspace",
            "main_url": "/api/v1/professional_network/portal/",
            "sub_apps": sorted([
                {"title": "Offer Service / Workspace", "url": "/api/v1/professional_network/portal/workspace/"},
                {"title": "Service Directory", "url": "/api/v1/professional_network/portal/"},
            ], key=lambda x: x["title"]),
        },
        "systems": {
            "id": "subSystems",
            "name": "Systems & AI Copilot",
            "short_name": "Systems",
            "icon": "fa-server",
            "color": "teal",
            "badge": "AI & Audit",
            "status": "Healthy",
            "description": "Analytics, Demand Forecast, AI Copilot & External Sync",
            "main_url": "/api/v1/systems/portal/",
            "sub_apps": [
                {"title": "Systems Command Center", "url": "/api/v1/systems/portal/"},
            ],
        },
    }


def build_users_module(badge: str, status: str, description: str, main_url: str, sub_apps: list[dict]) -> dict:
    return {
        "id": "subUsers",
        "name": "Users & Governance",
        "short_name": "Users",
        "icon": "fa-users-gear",
        "color": "rose",
        "badge": badge,
        "status": status,
        "description": description,
        "main_url": main_url,
        "sub_apps": sorted(sub_apps, key=lambda x: x["title"]),
    }


def get_executive_marketplace_module() -> dict:
    return {
        "id": "subMarketplace",
        "name": "Catalogue Marketplace",
        "short_name": "Marketplace",
        "icon": "fa-store",
        "color": "amber",
        "badge": "Buyer",
        "status": "Active",
        "description": "Browse & Purchase Approved Catalogues",
        "main_url": "/api/v1/catalogs/core_catalogs/marketplace/",
        "sub_apps": [
            {"title": "Browse Catalogues", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
            {"title": "My Cart", "url": "/api/v1/marketing_leads/carts/my-cart/"},
            {"title": "My Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
        ],
    }


def get_member_specific_modules() -> list[dict]:
    return [
        {
            "id": "subCatalogs",
            "name": "Catalogs & Supply",
            "short_name": "Catalogs",
            "icon": "fa-boxes-stacked",
            "color": "indigo",
            "badge": "Browse",
            "status": "Active",
            "description": "Browse Marketplace Catalogues & Wishlists",
            "main_url": "/api/v1/catalogs/core_catalogs/marketplace/",
            "sub_apps": [
                {"title": "Browse Catalogues", "url": "/api/v1/catalogs/core_catalogs/marketplace/"},
                {"title": "My Wishlist", "url": "/api/v1/catalogs/core_catalogs/wishlist/"},
            ],
        },
        {
            "id": "subOrders",
            "name": "Orders & Shopping",
            "short_name": "Orders",
            "icon": "fa-cart-shopping",
            "color": "amber",
            "badge": "Buyer",
            "status": "Active",
            "description": "Cart, Checkout, Orders & Notifications",
            "main_url": "/api/v1/marketing_leads/orders/my-orders/",
            "sub_apps": [
                {"title": "B2B RFQ Quotes", "url": "/api/v1/marketing_leads/customer_leads/portal/"},
                {"title": "Checkout", "url": "/api/v1/marketing_leads/checkout_flows/portal/"},
                {"title": "My Cart", "url": "/api/v1/marketing_leads/carts/my-cart/"},
                {"title": "My Orders", "url": "/api/v1/marketing_leads/orders/my-orders/"},
                {"title": "Notifications Inbox", "url": "/api/v1/marketing_leads/push_notifications/portal/"},
            ],
        },
    ]
