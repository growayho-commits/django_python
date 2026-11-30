# Hybrid Marketplace (Gronexo)

A full-stack B2B + B2C + Professional Services Hybrid Marketplace built with Django, following strict DDD (Domain-Driven Design), SoC (Separation of Concerns), and DRY architecture.

- Live Production URL: https://gronexo.duckdns.org/
- Architecture: 8 Domain App Groups + apps/common/

## Domain Apps
1. apps/common/ - Unified Split/Stacked Auth Portal (login, register, logout), All-India Location Coverage.
2. apps/catalogs/ - 14 sub-apps: 3-Way Catalogue Onboarding (Photo + AI Auto-Fill 2.0, External URL Import & Sync, 1-Click Map/Clone Existing), .glb 3D Viewer, Side-by-Side Compare, Faceted Filters.
3. apps/professional_network/ - Service Directory, Basic/Standard/Premium Packages, Booking Slots, Quote Replies, 10%/90% Service Commission Split.
4. apps/marketing_leads/ - Session Cart, Razorpay/Escrow/COD Checkout, Orders, B2B RFQ-to-Cart Conversion, Coupons, Push Notifications.
5. apps/finances/ - Escrow Hold/Release, Multi-Tier Commission Splitting, Payouts, Bank Accounts, Loyalty Wallet, 3-Type In-House GST Invoices, Razorpay Checkout Service.
6. apps/logistics/ - Shipments & Live Tracking, Logistics Partners, Warehouse Transfers, Return Pickups.
7. apps/customer_supports/ - Helpdesk Tickets, FAQs, Live Chat, Return/Refund Moderation (auto-syncs Logistics Return Pickup & Escrow Refund).
8. apps/systems/ - AI Shopping & Sourcing Concierge, AI Auto-RFQ, AI Business Copilot, Partner JSON Feed (/api/v1/systems/portal/external-feed/), Real-Time Two-Way Stock Webhook (/api/v1/systems/portal/external-stock-sync/).
9. apps/users/ - Role Hierarchy (Superuser -> Executive -> Merchant/Seller -> Member), Role Upgrade Requests, Referral Network Tree.

## Local Verification
    python manage.py migrate
    python manage.py check
    python cli/audit_routes.py

## Environment Variables (.env)
- SECRET_KEY, DEBUG (False in production), ALLOWED_HOSTS, CSRF_TRUSTED_ORIGINS
- RAZORPAY_KEY_ID & RAZORPAY_KEY_SECRET (UPI/Card/NetBanking Checkout)
- GEMINI_API_KEY (optional, enables Gemini Vision & AI Concierge)

## Production Deployment (Oracle Cloud)
    cd /home/ubuntu/django_python
    git pull origin main
    source venv/bin/activate
    python manage.py migrate --settings=settings.production
    sudo systemctl restart hybrid_marketplace
