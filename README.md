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


## Architecture Flow Chart

```mermaid
graph TD
    common -->|depends on| users
    common -->|depends on| catalogs
    common -->|depends on| professional_network
    common -->|depends on| logistics
    common -->|depends on| finances
    common -->|depends on| marketing_leads
    customer_supports -->|depends on| users
    customer_supports -->|depends on| marketing_leads
    customer_supports -->|depends on| logistics
    finances -->|depends on| marketing_leads
    finances -->|depends on| users
    finances -->|depends on| catalogs
    marketing_leads -->|depends on| users
    marketing_leads -->|depends on| finances
    marketing_leads -->|depends on| logistics
    marketing_leads -->|depends on| catalogs
    marketing_leads -->|depends on| systems
    systems -->|depends on| marketing_leads
    systems -->|depends on| catalogs
    systems -->|depends on| users
    systems -->|depends on| professional_network
    systems -->|depends on| finances
    systems -->|depends on| common
    catalogs -->|depends on| users
    catalogs -->|depends on| marketing_leads
    catalogs -->|depends on| common
    catalogs -->|depends on| professional_network
    users -->|depends on| professional_network
    users -->|depends on| catalogs
    users -->|depends on| marketing_leads
    logistics -->|depends on| users
    logistics -->|depends on| marketing_leads
    logistics -->|depends on| finances
    professional_network -->|depends on| users
    professional_network -->|depends on| finances
    professional_network -->|depends on| marketing_leads
    professional_network -->|depends on| common
    cli -->|depends on| users
    common --- ApprovalThreadMessage[Model: ApprovalThreadMessage]
    customer_supports --- FAQProfile[Model: FAQProfile]
    customer_supports --- LiveChatMessage[Model: LiveChatMessage]
    customer_supports --- HelpdeskTicket[Model: HelpdeskTicket]
    customer_supports --- ReturnRefundProfile[Model: ReturnRefundProfile]
    finances --- PaymentGatewayConfig[Model: PaymentGatewayConfig]
    finances --- EscrowTransaction[Model: EscrowTransaction]
    finances --- PayoutProfile[Model: PayoutProfile]
    finances --- LoyaltyWallet[Model: LoyaltyWallet]
    finances --- WalletTransaction[Model: WalletTransaction]
    finances --- TaxProfile[Model: TaxProfile]
    finances --- InHouseGSTInvoice[Model: InHouseGSTInvoice]
    finances --- CommissionProfile[Model: CommissionProfile]
    finances --- BankAccountProfile[Model: BankAccountProfile]
    marketing_leads --- OrderProfile[Model: OrderProfile]
    marketing_leads --- OrderItem[Model: OrderItem]
    marketing_leads --- AdsCampaignProfile[Model: AdsCampaignProfile]
    marketing_leads --- CouponDiscountProfile[Model: CouponDiscountProfile]
    marketing_leads --- Wishlist[Model: Wishlist]
    marketing_leads --- CustomerLeadProfile[Model: CustomerLeadProfile]
    marketing_leads --- CartProfile[Model: CartProfile]
    marketing_leads --- CartItem[Model: CartItem]
    marketing_leads --- CheckoutProfile[Model: CheckoutProfile]
    marketing_leads --- PushNotificationProfile[Model: PushNotificationProfile]
    systems --- AnalyticsProfile[Model: AnalyticsProfile]
    systems --- AuditLogProfile[Model: AuditLogProfile]
    systems --- IntegrationProfile[Model: IntegrationProfile]
    catalogs --- ReviewRatingProfile[Model: ReviewRatingProfile]
    catalogs --- CategoryProfile[Model: CategoryProfile]
    catalogs --- SearchFilterProfile[Model: SearchFilterProfile]
    catalogs --- SpecificationProfile[Model: SpecificationProfile]
    catalogs --- PricingTierProfile[Model: PricingTierProfile]
    catalogs --- BundleKitProfile[Model: BundleKitProfile]
    catalogs --- CatalogWishlistProfile[Model: CatalogWishlistProfile]
    catalogs --- AttributeProfile[Model: AttributeProfile]
    catalogs --- PricingExtraProfile[Model: PricingExtraProfile]
    catalogs --- CatalogVariantProfile[Model: CatalogVariantProfile]
    catalogs --- CatalogMediaProfile[Model: CatalogMediaProfile]
    catalogs --- CoreCatalogProfile[Model: CoreCatalogProfile]
    catalogs --- InventoryProfile[Model: InventoryProfile]
    catalogs --- CatalogStatusProfile[Model: CatalogStatusProfile]
    users --- UserAddress[Model: UserAddress]
    users --- BusinessProfile[Model: BusinessProfile]
    users --- IndividualProfile[Model: IndividualProfile]
    users --- InternalMail[Model: InternalMail]
    users --- RoleUpgradeRequest[Model: RoleUpgradeRequest]
    users --- RoleRequestMessage[Model: RoleRequestMessage]
    users --- SuperuserProfile[Model: SuperuserProfile]
    users --- SellerProfile[Model: SellerProfile]
    users --- ExecutiveProfile[Model: ExecutiveProfile]
    users --- MerchantProfile[Model: MerchantProfile]
    users --- MemberProfile[Model: MemberProfile]
    logistics --- LogisticsReturnProfile[Model: LogisticsReturnProfile]
    logistics --- LogisticsPartnerProfile[Model: LogisticsPartnerProfile]
    logistics --- WarehouseTransferProfile[Model: WarehouseTransferProfile]
    logistics --- ShipmentProfile[Model: ShipmentProfile]
    professional_network --- SearchLog[Model: SearchLog]
    professional_network --- ProviderAvailability[Model: ProviderAvailability]
    professional_network --- ProfessionalProfile[Model: ProfessionalProfile]
    professional_network --- ProfessionalMedia[Model: ProfessionalMedia]
    professional_network --- ProfessionalStory[Model: ProfessionalStory]
    professional_network --- ProfessionalEvent[Model: ProfessionalEvent]
    professional_network --- ProfessionalProfile[Model: ProfessionalProfile]
    professional_network --- ServiceRequest[Model: ServiceRequest]
    professional_network --- SkillRating[Model: SkillRating]
    professional_network --- SkillEnquiry[Model: SkillEnquiry]
    professional_network --- ServiceCategory[Model: ServiceCategory]
    professional_network --- ServiceAttribute[Model: ServiceAttribute]
    professional_network --- ServiceListing[Model: ServiceListing]
    professional_network --- ServiceVariationPlan[Model: ServiceVariationPlan]
```
