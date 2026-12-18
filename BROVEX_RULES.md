# Brovex Main Rules (10 Non-Negotiable Principles)

Every code change and UI update in Brovex must follow these rules:

1. **Change-Impact Check First (Preserve Working Logic)**
   - Before modifying or replacing any existing working feature: state (a) current working flow, (b) what changes and what stays untouched, and (c) ask for user approval. Never silently delete old working code.
2. **SoC (Separation of Concerns)**
   - HTML = layout/structure only; CSS/JS = `static/`; Views = thin routing; Business logic = `services/`; DB queries = `selectors/`.
3. **DRY (Don't Repeat Yourself)**
   - Maintain one shared Design System (`static/css/brovex_ui.css`), reusable partial templates (`_form`, `_table`, `_modal`), and shared service helpers. No copy-pasted CSS/logic across pages.
4. **DDD (Domain-Driven Design)**
   - Keep clean boundaries per app (Catalogues, Orders, Finances, Services, AI Gateway). Each domain owns its models and rules cleanly.
5. **Essential-First UI (85-95% Screen Utilization)**
   - Match Amazon / Flipkart / Meesho density: only essential info upfront, zero wasted padding or empty wrapper boxes. Keep secondary controls inside tabs, accordions, action menus, or modals.
6. **Strict Privacy + GS1 vs Internal Code Separation**
   - Never leak one Seller's Selling Price, Stock, Cost, Supplier, or Expiry to another Seller.
   - Global/branded items (`barcode_gtin`): genuine GS1 Mod-10 standard barcodes ONLY (`EAN-8`, `UPC-A`, `EAN-13`, `ISBN-13`, `GTIN-14`). Never fabricate GS1 numbers.
   - Own manufactured / local / unbranded items (`sku` / internal Barcode or QR): custom private codes allowed for shop POS & warehouse scanning, with `barcode_gtin` kept blank.
7. **Reuse Before Rebuild & Zero-Cost Code First**
   - Check existing helpers/APIs before writing new code. Keep deterministic logic (GS1 validation, stock math, order status, FAQ) in Python code before calling any AI API.
8. **Backward Compatibility, No Data Loss & Undo Safety**
   - Merges, migrations, and bulk edits must never destroy existing Orders, Payments, GST records, Variant GTINs, or Seller data. Maintain audit/merge logs with revert capability.
9. **Language & Terminology**
   - Chat in Tamil (mirror Tanglish if used). All code, comments, and HTML/UI labels strictly in English. Always use `Superuser` (never `Admin`).
10. **Safe Git, Bash & Verification**
    - Never run `git add -A` (stage explicit files only). Never use `set -e` in interactive bash commands. Run `manage.py check` and verify before live deploy.
