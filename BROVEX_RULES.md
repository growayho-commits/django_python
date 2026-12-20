# Brovex Main Engineering & Product Rules (11 Non-Negotiable Principles)

1. **Change-Impact Check First (Preserve Working Logic)**
   - Before modifying or replacing any existing working feature: clearly explain (a) current working flow, (b) what changes and what stays untouched, and (c) ask for user approval before proceeding. Never silently delete old working code.
2. **SoC (Separation of Concerns)**
   - HTML = layout/structure only; CSS/JS = `static/`; Views = thin routing; Business logic = `services/`; DB queries = `selectors/`.
3. **DRY (Don't Repeat Yourself)**
   - One shared Design System (`static/css/brovex_design_system.css`, `static/js/brovex_design_system.js`), reusable partial templates, and shared service helpers. No copy-pasted CSS/logic.
4. **DDD (Domain-Driven Design)**
   - Keep clean boundaries per app (Catalogues, Orders, Finances, Services, Logistics, AI Gateway).
5. **Essential-First UI (85-95% Screen Utilization)**
   - Show only essential info upfront; secondary/advanced controls go inside tabs, accordions, `⋮` menus / Bottom Sheets, or modals.
6. **Strict Privacy + GS1 vs Internal Code Separation**
   - Never leak one Seller's Selling Price, Stock, Cost, Supplier, or Expiry to another Seller.
   - Branded global items (`barcode_gtin`): genuine GS1 Mod-10 ONLY. Unbranded/local items (`sku` / internal code): private shop codes/QRs only, keeping `barcode_gtin` blank.
7. **Reuse Before Rebuild & ₹0 Code First**
   - Keep deterministic logic in Python before calling any AI API.
8. **Backward Compatibility, No Data Loss & Undo Safety**
   - Migrations and edits must never destroy Orders, Payments, GST records, Variant GTINs, or Seller data.
9. **Language & Terminology**
   - Chat in **Tamil**. All code, comments, and HTML/UI labels strictly in **English**. Always use **`Superuser`** (never `Admin`), **`2. PURCHASE VIEW`** / **`4. SALES VIEW`**.
10. **Safe Git, Bash & Verification**
    - NEVER run `git add -A` (stage explicit files only). NEVER use `set -e` in interactive bash (chain with `&&`). Run `manage.py check` before `./deploy_live.sh`.
11. **Mandatory Template Hierarchy & Strict Scope Boundary (`base.html` → `master.html` → `search.html`)**
    - **`templates/base.html`**: Outer shell (Page Title, `Connect · Collaborate · Thrive`, Topbar menu, Light/Dark, `Aa` Comfort switch, central `brovex_design_system.css`).
    - **`templates/master.html`**: Workspaces/listings/management pages ONLY (`master_top`, `master_search`, `master_body`, global sort, `#brxMasterModal`, `⋮` menus/Bottom Sheet). Rules stay strictly scoped to `.brx-master-shell`.
    - **`templates/search.html`**: Reuse `{% include "search.html" %}` wherever Add/Upload/URL/Scan/Search is needed.
    - Non-`master.html` pages (`guest_home`, `auth_portal`, `erp_workspace`, `mini_storefront`, `pwa_install`, print views) must NOT be mixed with `.brx-master-shell` layout rules.
