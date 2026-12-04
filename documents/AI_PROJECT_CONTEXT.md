# AI PROJECT CONTEXT & HANDSHAKE REPORT
> Mode: COMPLETE PROJECT | Views: ALL

=== 0. PROJECT METRICS & STATISTICS ===
 • Total Files Scanned : 2160
 • Python (.py) Files  : 1923
 • Total Lines of Code : 23946 lines

=== 1. TREE VIEW STRUCTURE ===
# django_python/
- `, json, urllib.request, urllib.parse, io`
- `.env.example`
- `.gitignore`
- `README.md`
- `SECURITY.md`
- `admin.py  [Lines: 0]`
- `cli.py  [Lines: 114]`
- `db.sqlite3`
- `deploy_live.sh`
- `deploy_ubuntu.sh`
- `generate_app_conf.py  [Lines: 100]`
- `ku)`
- `manage.py  [Lines: 14]`
- `plash(q)`
- `preview.sh`
- `rename_merchant_to_merchants.py  [Lines: 150]`
- `requirements.txt`
- `t.urlopen(urllib.request.Request(u, headers=hdr), timeout=20).read()`
- `vc_queries = {`
- **static/**
- **core/**
    - `__init__.py  [Lines: 0]`
    - `asgi.py  [Lines: 16]`
    - `contantcs.py  [Lines: 0]`
    - `urls.py  [Lines: 29]`
    - `wsgi.py  [Lines: 16]`
- **templates/**
    - `base.html`
    - `base1.html`
    - **common/**
        - `auth_portal.html`
    - **partials/**
        - `ai_concierge_widget.html`
        - `approval_thread_box.html`
- **apps/**
    - `__init__.py  [Lines: 0]`
    - **common/**
        - `__init__.py  [Lines: 0]`
        - `address.py  [Lines: 26]`
        - `admin.py  [Lines: 5]`
        - `apps.py  [Lines: 6]`
        - `auth_views.py  [Lines: 66]`
        - `choices.py  [Lines: 12]`
        - `conf.py  [Lines: 8]`
        - `location_service.py  [Lines: 70]`
        - `models.py  [Lines: 23]`
        - `serializer.py  [Lines: 31]`
        - `tests.py  [Lines: 3]`
        - `urls.py  [Lines: 13]`
        - `views.py  [Lines: 13]`
        - **migrations/**
            - `0001_initial.py  [Lines: 34]`
            - `__init__.py  [Lines: 0]`
        - **management/**
            - `__init__.py  [Lines: 0]`
            - **commands/**
                - `__init__.py  [Lines: 0]`
                - `reset_and_seed_fresh.py  [Lines: 197]`
                - `seed_demo_data.py  [Lines: 146]`
        - **services/**
            - `__init__.py  [Lines: 0]`
            - `approval_workflow_service.py  [Lines: 70]`
    - **customer_supports/**
        - `__init__.py  [Lines: 0]`
        - `urls.py  [Lines: 13]`
        - **faqs/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `urls.py  [Lines: 9]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 25]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `faq_form.py  [Lines: 12]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `faq_profile.py  [Lines: 11]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **customer_supports/**
                    - `support_portal.html`
                - **faqs/**
                    - `faq_form.html`
                    - `faq_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `faq_views.py  [Lines: 30]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **live_chats/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 3]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `consumers.py  [Lines: 46]`
            - `urls.py  [Lines: 9]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 28]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `chat_form.py  [Lines: 10]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 0]`
                - `chat_profile.py  [Lines: 12]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **live_chats/**
                    - `room.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `chat_views.py  [Lines: 18]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **helpdesk_tickets/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 9]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 25]`
                - `0002_initial.py  [Lines: 23]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `ticket_form.py  [Lines: 13]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `ticket_profile.py  [Lines: 26]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **helpdesk_tickets/**
                    - `ticket_form.html`
                    - `ticket_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `ticket_views.py  [Lines: 23]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **selectors/**
            - `portal_selectors.py  [Lines: 14]`
            - `support_portal_selectors.py  [Lines: 40]`
        - **services/**
            - `support_portal_service.py  [Lines: 73]`
        - **return_refunds/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 9]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 25]`
                - `0002_initial.py  [Lines: 23]`
                - `0003_returnrefundprofile_admin_notes_and_more.py  [Lines: 23]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `refund_form.py  [Lines: 13]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `refund_profile.py  [Lines: 30]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **return_refunds/**
                    - `refund_form.html`
                    - `refund_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `refund_views.py  [Lines: 23]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **views/**
            - `support_portal_views.py  [Lines: 99]`
    - **finances/**
        - `__init__.py  [Lines: 0]`
        - `urls.py  [Lines: 25]`
        - **payment_gateways/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_remove_paymentgatewayconfig_api_key_and_more.py  [Lines: 63]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `gateway_profile.py  [Lines: 42]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **finances/**
                    - `bank_accounts.html`
                    - `escrow_dashboard.html`
                    - `gst_invoice_print.html`
                    - `gst_invoices.html`
                    - `loyalty_wallet.html`
                    - `payouts_portal.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 3]`
                - `escrow_service.py  [Lines: 55]`
                - `gateway_service.py  [Lines: 16]`
                - `razorpay_service.py  [Lines: 77]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `gateway_serializer.py  [Lines: 8]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `gateway_views.py  [Lines: 9]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **payouts/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 25]`
                - `0002_initial.py  [Lines: 23]`
                - `0003_loyaltywallet_wallettransaction.py  [Lines: 38]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `payout_profile.py  [Lines: 41]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `payout_service.py  [Lines: 14]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `payout_serializer.py  [Lines: 8]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `payout_views.py  [Lines: 9]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **taxes/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 24]`
                - `0002_inhousegstinvoice.py  [Lines: 38]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `tax_profile.py  [Lines: 55]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 3]`
                - `gst_invoice_service.py  [Lines: 108]`
                - `tax_service.py  [Lines: 11]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `tax_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `tax_views.py  [Lines: 9]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **selectors/**
            - `finance_portal_selectors.py  [Lines: 64]`
            - `small_selectors.py  [Lines: 18]`
        - **commissions/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 5]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_initial.py  [Lines: 23]`
                - `0003_commissionprofile_order_ref_and_more.py  [Lines: 30]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `commission_profile.py  [Lines: 30]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
                - `commission_split_service.py  [Lines: 101]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 0]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **services/**
            - `finance_portal_service.py  [Lines: 69]`
        - **bank_accounts/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 27]`
                - `0002_initial.py  [Lines: 23]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `bank_account_profile.py  [Lines: 15]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `bank_account_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `bank_account_views.py  [Lines: 9]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **views/**
            - `escrow_bank_views.py  [Lines: 58]`
            - `finance_portal_views.py  [Lines: 12]`
            - `gst_invoice_views.py  [Lines: 34]`
            - `payout_wallet_views.py  [Lines: 59]`
    - **marketing_leads/**
        - `__init__.py  [Lines: 0]`
        - `conf.py  [Lines: 0]`
        - `urls.py  [Lines: 13]`
        - **orders/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 13]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 17]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 37]`
                - `0002_initial.py  [Lines: 28]`
                - `0003_orderitem_catalogue_orderitem_variant_label_and_more.py  [Lines: 107]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 3]`
                - `order_profile.py  [Lines: 47]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **orders/**
                    - `my_orders.html`
                    - `order_detail.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `portal_selectors.py  [Lines: 26]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `order_service.py  [Lines: 30]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `order_serializer.py  [Lines: 19]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `order_portal_views.py  [Lines: 67]`
                - `order_views.py  [Lines: 31]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **ads_campaigns/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 30]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `campaign_profile.py  [Lines: 25]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 0]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **coupons_discounts/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 10]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 28]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `coupon_profile.py  [Lines: 21]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **coupons_discounts/**
                    - `manage_coupons.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `portal_selectors.py  [Lines: 16]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `coupon_service.py  [Lines: 27]`
                - `portal_services.py  [Lines: 18]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `coupon_serializer.py  [Lines: 10]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `coupon_portal_views.py  [Lines: 58]`
                - `coupon_views.py  [Lines: 11]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **wishlists/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 5]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `wishlists_dtos.py  [Lines: 6]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `wishlist_profile.py  [Lines: 16]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `portal_selectors.py  [Lines: 7]`
                - `wishlists_selectors.py  [Lines: 6]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `wishlists_service.py  [Lines: 16]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `wishlist_serializer.py  [Lines: 8]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `wishlist_views.py  [Lines: 14]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **customer_leads/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 10]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 27]`
                - `0002_customerleadprofile_catalogue_and_more.py  [Lines: 42]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `lead_profile.py  [Lines: 40]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **customer_leads/**
                    - `rfq_leads.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `portal_selectors.py  [Lines: 35]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `lead_service.py  [Lines: 19]`
                - `portal_services.py  [Lines: 29]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `lead_serializer.py  [Lines: 10]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `lead_portal_views.py  [Lines: 79]`
                - `lead_views.py  [Lines: 11]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **carts/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 13]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 16]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 33]`
                - `0002_initial.py  [Lines: 28]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 3]`
                - `cart_profile.py  [Lines: 25]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **carts/**
                    - `my_cart.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `portal_selectors.py  [Lines: 27]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `cart_service.py  [Lines: 106]`
                - `cart_summary_service.py  [Lines: 85]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `cart_serializer.py  [Lines: 16]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `cart_portal_views.py  [Lines: 57]`
                - `cart_views.py  [Lines: 30]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **checkout_flows/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 17]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 27]`
                - `0002_initial.py  [Lines: 23]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `checkout_profile.py  [Lines: 25]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **checkout_flows/**
                    - `checkout_portal.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `portal_selectors.py  [Lines: 12]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `checkout_service.py  [Lines: 26]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `checkout_serializer.py  [Lines: 10]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `checkout_portal_views.py  [Lines: 99]`
                - `checkout_views.py  [Lines: 11]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **push_notifications/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 10]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 24]`
                - `0002_initial.py  [Lines: 23]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `notification_profile.py  [Lines: 15]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **push_notifications/**
                    - `notifications_inbox.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `portal_selectors.py  [Lines: 17]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 3]`
                - `notification_service.py  [Lines: 23]`
                - `portal_services.py  [Lines: 11]`
                - `whatsapp_service.py  [Lines: 56]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `notification_serializer.py  [Lines: 10]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `notification_portal_views.py  [Lines: 49]`
                - `notification_views.py  [Lines: 16]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
    - **systems/**
        - `__init__.py  [Lines: 0]`
        - `urls.py  [Lines: 30]`
        - **analytics/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 25]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `analytics_profile.py  [Lines: 13]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **systems/**
                    - `command_center.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 3]`
                - `analytics_service.py  [Lines: 19]`
                - `forecasting_service.py  [Lines: 41]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `analytics_serializer.py  [Lines: 10]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `analytics_views.py  [Lines: 11]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **selectors/**
            - `small_selectors.py  [Lines: 14]`
            - `systems_portal_selectors.py  [Lines: 56]`
        - **services/**
            - `ai_auto_rfq_service.py  [Lines: 47]`
            - `ai_concierge_service.py  [Lines: 194]`
            - `copilot_service.py  [Lines: 26]`
            - `stock_sync_service.py  [Lines: 70]`
            - `systems_portal_service.py  [Lines: 36]`
        - **audits/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 25]`
                - `0002_initial.py  [Lines: 23]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `audit_profile.py  [Lines: 16]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `audit_service.py  [Lines: 15]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `audit_serializer.py  [Lines: 10]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `audit_views.py  [Lines: 11]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **integrations/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 27]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `integration_profile.py  [Lines: 15]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 3]`
                - `integration_service.py  [Lines: 19]`
                - `notebooklm_service.py  [Lines: 36]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `integration_serializer.py  [Lines: 13]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `integration_views.py  [Lines: 11]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **views/**
            - `ai_api_views.py  [Lines: 55]`
            - `command_center_views.py  [Lines: 65]`
            - `external_api_views.py  [Lines: 99]`
            - `systems_portal_views.py  [Lines: 26]`
    - **catalogs/**
        - `__init__.py  [Lines: 0]`
        - `urls.py  [Lines: 20]`
        - **reviews_ratings/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 27]`
                - `0002_reviewratingprofile_catalogue_and_more.py  [Lines: 37]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `review_rating_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `review_rating_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `reviews_ratings_dtos.py  [Lines: 10]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `review_rating_profile.py  [Lines: 29]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **reviews_ratings/**
                    - `review_rating_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `review_rating_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `review_rating_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `review_rating_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `review_rating_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **categories/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_categoryprofile_google_taxonomy_id_and_more.py  [Lines: 24]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `category_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `category_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `category_profile.py  [Lines: 17]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **categories/**
                    - `category_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **management/**
                - **commands/**
                    - `import_google_taxonomy.py  [Lines: 70]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `category_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `category_service.py  [Lines: 18]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `category_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `category_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **search_filters/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `search_filter_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `search_filter_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `search_filters_dtos.py  [Lines: 9]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `search_filter_profile.py  [Lines: 12]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **search_filters/**
                    - `search_filter_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `search_filter_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `search_filter_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `search_filter_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `search_filter_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **specifications/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 25]`
                - `0002_alter_specificationprofile_options_and_more.py  [Lines: 52]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `specification_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `specification_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `specifications_dtos.py  [Lines: 12]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `specification_profile.py  [Lines: 23]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **specifications/**
                    - `specification_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `specification_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `specification_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `specification_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `specification_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **pricing_tiers/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 27]`
                - `0002_alter_pricingtierprofile_options_and_more.py  [Lines: 43]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `pricing_tier_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `pricing_tier_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `pricing_dtos.py  [Lines: 14]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `pricing_tier_profile.py  [Lines: 40]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **pricing_tiers/**
                    - `pricing_tier_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `pricing_tier_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `pricing_tier_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `pricing_tier_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `pricing_tier_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **bundles_kits/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_bundlekitprofile_catalogues_and_more.py  [Lines: 32]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `bundle_kit_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `bundle_kit_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `bundles_kits_dtos.py  [Lines: 7]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `bundle_kit_profile.py  [Lines: 27]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **bundles_kits/**
                    - `bundle_kit_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `bundle_kit_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `bundle_kit_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `bundle_kit_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `bundle_kit_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **catalog_wishlist/**
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `conf.py  [Lines: 8]`
            - `urls.py  [Lines: 8]`
            - **migrations/**
                - `0001_initial.py  [Lines: 28]`
                - `0002_catalogwishlistprofile_catalogue_and_more.py  [Lines: 37]`
                - `__init__.py  [Lines: 0]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `catalog_wishlist_validators.py  [Lines: 6]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `catalog_wishlist_forms.py  [Lines: 7]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `catalog_wishlist_profile.py  [Lines: 33]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **catalog_wishlist/**
                    - `catalog_wishlist_list.html`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `catalog_wishlist_selectors.py  [Lines: 4]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `catalog_wishlist_service.py  [Lines: 10]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `catalog_wishlist_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `catalog_wishlist_views.py  [Lines: 22]`
        - **attributes/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_attributeprofile_category_and_more.py  [Lines: 45]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `attribute_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `attribute_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `attribute_profile.py  [Lines: 34]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **attributes/**
                    - `attribute_list.html`
                - **catalogs/**
                    - **attributes/**
                        - `attribute_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **management/**
                - `__init__.py  [Lines: 0]`
                - **commands/**
                    - `__init__.py  [Lines: 0]`
                    - `seed_worldwide_attributes.py  [Lines: 42]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `attribute_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `attribute_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `attribute_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `attribute_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **pricing_extras/**
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `conf.py  [Lines: 8]`
            - `urls.py  [Lines: 8]`
            - **migrations/**
                - `0001_initial.py  [Lines: 37]`
                - `__init__.py  [Lines: 0]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `pricing_extra_validators.py  [Lines: 6]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `pricing_extra_forms.py  [Lines: 7]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `pricing_extra_profile.py  [Lines: 64]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **pricing_extras/**
                    - `pricing_extra_list.html`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `pricing_extra_selectors.py  [Lines: 4]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `pricing_extra_service.py  [Lines: 10]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `pricing_extra_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `pricing_extra_views.py  [Lines: 22]`
        - **variants/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 29]`
                - `0002_remove_catalogvariantprofile_price_and_more.py  [Lines: 43]`
                - `0003_catalogvariantprofile_attributes_json_and_more.py  [Lines: 28]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `variant_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `variant_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `variant_profile.py  [Lines: 29]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **variants/**
                    - `variant_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `variant_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `variant_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `variant_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `variant_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **catalog_medias/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_alter_catalogmediaprofile_options_and_more.py  [Lines: 48]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `catalog_media_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `catalog_media_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `catalog_media_dtos.py  [Lines: 13]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `catalog_media_profile.py  [Lines: 29]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **catalog_medias/**
                    - `catalog_media_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `catalog_media_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `catalog_media_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `catalog_media_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `catalog_media_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **management/**
            - `__init__.py  [Lines: 0]`
            - **commands/**
                - `__init__.py  [Lines: 0]`
        - **core_catalogs/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 44]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_corecatalogprofile_base_price_and_more.py  [Lines: 32]`
                - `0003_alter_corecatalogprofile_options_and_more.py  [Lines: 101]`
                - `0004_corecatalogprofile_certifications_and_more.py  [Lines: 79]`
                - `0005_alter_corecatalogprofile_approval_status.py  [Lines: 18]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `core_catalog_validators.py  [Lines: 18]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `core_catalog_forms.py  [Lines: 23]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `core_catalog_dtos.py  [Lines: 16]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `core_catalog_models.py  [Lines: 138]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **catalogs/**
                    - `catalogue_detail.html`
                    - `catalogue_marketplace.html`
                    - `catalogue_workspace.html`
                    - `configure_catalogue_pricing.html`
                    - `manage_bundles.html`
                    - `manage_catalogue_details.html`
                    - `manage_categories.html`
                    - `my_wishlist.html`
                    - `product_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **management/**
                - `__init__.py  [Lines: 0]`
                - **commands/**
                    - `__init__.py  [Lines: 0]`
                    - `reset_and_seed_all.py  [Lines: 840]`
                    - `sync_external_catalogues.py  [Lines: 17]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `catalogue_portal_selectors.py  [Lines: 147]`
                - `core_catalog_selectors.py  [Lines: 98]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `ai_catalogue_analyzer.py  [Lines: 119]`
                - `buyer_action_service.py  [Lines: 105]`
                - `catalogue_onboarding_service.py  [Lines: 183]`
                - `catalogue_portal_service.py  [Lines: 6]`
                - `core_catalog_service.py  [Lines: 16]`
                - `delivery_coverage_service.py  [Lines: 42]`
                - `india_locations.py  [Lines: 838]`
                - `marketplace_tier_service.py  [Lines: 53]`
                - `pricing_calculator_service.py  [Lines: 99]`
                - `workspace_extras_service.py  [Lines: 144]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `core_catalog_serializer.py  [Lines: 17]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `action_portal_views.py  [Lines: 83]`
                - `catalogue_portal_views.py  [Lines: 25]`
                - `core_catalog_views.py  [Lines: 22]`
                - `management_portal_views.py  [Lines: 157]`
                - `marketplace_portal_views.py  [Lines: 173]`
                - `onboarding_api_views.py  [Lines: 52]`
                - `workspace_portal_views.py  [Lines: 201]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **inventories/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 27]`
                - `0002_inventoryprofile_owner_inventoryprofile_product.py  [Lines: 27]`
                - `0003_remove_inventoryprofile_product_and_more.py  [Lines: 46]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `inventory_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `inventory_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `inventory_dtos.py  [Lines: 8]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `inventory_profile.py  [Lines: 42]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **inventories/**
                    - `inventory_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `inventory_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `inventory_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `inventory_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `inventory_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **catalog_statuses/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `catalog_status_validators.py  [Lines: 6]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `catalog_status_forms.py  [Lines: 7]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `catalog_status_dtos.py  [Lines: 9]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `catalog_status_profile.py  [Lines: 12]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **catalog_statuses/**
                    - `catalog_status_list.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `catalog_status_selectors.py  [Lines: 4]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `catalog_status_service.py  [Lines: 10]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `catalog_status_serializer.py  [Lines: 7]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `catalog_status_views.py  [Lines: 22]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
    - **users/**
        - `__init__.py  [Lines: 0]`
        - `urls.py  [Lines: 11]`
        - **superusers/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 10]`
            - `apps.py  [Lines: 5]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 11]`
            - `constants.py  [Lines: 10]`
            - `context_processors.py  [Lines: 24]`
            - `permissions.py  [Lines: 71]`
            - `urls.py  [Lines: 33]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 161]`
                - `0002_rename_rolerequest_roleupgraderequest_and_more.py  [Lines: 23]`
                - `0003_coreuser_must_change_password_coreuser_referral_code_and_more.py  [Lines: 30]`
                - `0004_roleupgraderequest_department_and_more.py  [Lines: 50]`
                - `0005_alter_roleupgraderequest_status_rolerequestmessage.py  [Lines: 34]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 3]`
                - `common_profile_forms.py  [Lines: 42]`
                - `core_users_forms.py  [Lines: 66]`
                - `role_forms.py  [Lines: 37]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 11]`
                - `address.py  [Lines: 40]`
                - `business_profile.py  [Lines: 26]`
                - `core_user.py  [Lines: 56]`
                - `individual_profile.py  [Lines: 21]`
                - `internal_mail.py  [Lines: 14]`
                - `role_upgrade_request.py  [Lines: 98]`
                - `superuser_models.py  [Lines: 11]`
            - **permissions/**
                - `__init__.py  [Lines: 70]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **superusers/**
                    - `common_profile.html`
                    - `compose_mail.html`
                    - `dashboard.html`
                    - `guest_home.html`
                    - `guest_services.html`
                    - `in_account_register.html`
                    - `login.html`
                    - `logout.html`
                    - `manage_assignments.html`
                    - `manage_role_requests.html`
                    - `network_tree.html`
                    - `register.html`
                    - `update_requirement.html`
                    - **partials/**
                        - `tree_node.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `navigation_selectors.py  [Lines: 6]`
                - `portal_selectors.py  [Lines: 130]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 3]`
                - `governance_hub_service.py  [Lines: 114]`
                - `internal_mail_service.py  [Lines: 16]`
                - `menu_registry.py  [Lines: 203]`
                - `navigation_service.py  [Lines: 115]`
                - `network_tree_builder.py  [Lines: 119]`
                - `network_tree_service.py  [Lines: 52]`
                - `portal_services.py  [Lines: 35]`
                - `role_request_service.py  [Lines: 89]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 3]`
                - `role_request_serializer.py  [Lines: 10]`
                - `superuser_serializers.py  [Lines: 8]`
            - **views/**
                - `__init__.py  [Lines: 24]`
                - `assignment_views.py  [Lines: 108]`
                - `auth_views.py  [Lines: 107]`
                - `common_profile_views.py  [Lines: 62]`
                - `internal_mail_views.py  [Lines: 51]`
                - `network_views.py  [Lines: 39]`
                - `role_request_admin_views.py  [Lines: 78]`
                - `role_request_api_views.py  [Lines: 61]`
                - `role_request_submit_views.py  [Lines: 70]`
                - `role_request_views.py  [Lines: 26]`
                - `superuser_views.py  [Lines: 106]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **docs/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **sellers/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 5]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 11]`
            - `constants.py  [Lines: 0]`
            - `context_processors.py  [Lines: 129]`
            - `urls.py  [Lines: 15]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_initial.py  [Lines: 23]`
                - `0003_sellerprofile_assigned_executive_and_more.py  [Lines: 25]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `seller_profile.py  [Lines: 37]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **sellers/**
                    - `dashboard.html`
                    - `inventory.html`
                    - `navbar.html`
                    - `orders.html`
                    - `overview.html`
                    - `payouts.html`
                    - `products.html`
                    - `profile.html`
                    - `support.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `portal_selectors.py  [Lines: 29]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `portal_services.py  [Lines: 23]`
                - `seller_service.py  [Lines: 20]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `seller_serializer.py  [Lines: 8]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `seller_views.py  [Lines: 95]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **docs/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **executives/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 5]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 11]`
            - `constants.py  [Lines: 0]`
            - `context_processors.py  [Lines: 19]`
            - `urls.py  [Lines: 20]`
            - **exceptions/**
                - `__init__.py  [Lines: 0]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_initial.py  [Lines: 23]`
                - `0003_executiveprofile_assigned_activities_and_more.py  [Lines: 23]`
                - `__init__.py  [Lines: 0]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 0]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 0]`
            - **tasks/**
                - `__init__.py  [Lines: 0]`
            - **models/**
                - `__init__.py  [Lines: 1]`
                - `executive_profile.py  [Lines: 42]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 0]`
                - **executives/**
                    - `commissions.html`
                    - `dashboard.html`
                    - `inspections.html`
                    - `leads.html`
                    - `navbar.html`
                    - `onboarding.html`
                    - `overview.html`
                    - `profile.html`
                    - `reports.html`
            - **listeners/**
                - `__init__.py  [Lines: 0]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `portal_selectors.py  [Lines: 8]`
            - **tests/**
                - `__init__.py  [Lines: 0]`
            - **services/**
                - `__init__.py  [Lines: 1]`
                - `executive_nav_service.py  [Lines: 112]`
                - `executive_service.py  [Lines: 20]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 0]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 1]`
                - `executive_serializer.py  [Lines: 8]`
            - **views/**
                - `__init__.py  [Lines: 1]`
                - `executive_views.py  [Lines: 47]`
            - **interfaces/**
                - `__init__.py  [Lines: 0]`
            - **docs/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 0]`
        - **merchants/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 11]`
            - `constants.py  [Lines: 0]`
            - `context_processors.py  [Lines: 112]`
            - `urls.py  [Lines: 15]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `0002_initial.py  [Lines: 23]`
                - `0003_merchantprofile_assigned_executive_and_more.py  [Lines: 25]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `merchants_profile.py  [Lines: 36]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **merchants/**
                    - `bundles.html`
                    - `catalogs.html`
                    - `dashboard.html`
                    - `finances.html`
                    - `logistics.html`
                    - `navbar.html`
                    - `orders.html`
                    - `overview.html`
                    - `profile.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `merchants_service.py  [Lines: 20]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `merchants_serializer.py  [Lines: 8]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `merchants_views.py  [Lines: 37]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **docs/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **members/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 5]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 11]`
            - `constants.py  [Lines: 0]`
            - `context_processors.py  [Lines: 111]`
            - `urls.py  [Lines: 15]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 25]`
                - `0002_initial.py  [Lines: 28]`
                - `0003_memberprofile_assigned_seller.py  [Lines: 20]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 3]`
                - `role_forms.py  [Lines: 13]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `member_profile.py  [Lines: 38]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **members/**
                    - `cart.html`
                    - `catalogs.html`
                    - `dashboard.html`
                    - `finances.html`
                    - `orders.html`
                    - `overview.html`
                    - `profile.html`
                    - `requests.html`
                    - `services.html`
                    - `submit_role_request.html`
                    - `support.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **management/**
                - `__init__.py  [Lines: 0]`
                - `admin.py  [Lines: 3]`
                - **commands/**
                    - `__init__.py  [Lines: 2]`
                    - `show_users.py  [Lines: 75]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `portal_selectors.py  [Lines: 22]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `member_service.py  [Lines: 20]`
                - `portal_services.py  [Lines: 28]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `member_serializer.py  [Lines: 8]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `member_views.py  [Lines: 132]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **docs/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
    - **logistics/**
        - `__init__.py  [Lines: 0]`
        - `urls.py  [Lines: 17]`
        - **returns/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 28]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `return_profile.py  [Lines: 20]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 0]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **selectors/**
            - `logistics_portal_selectors.py  [Lines: 51]`
        - **services/**
            - `courier_simulator_service.py  [Lines: 39]`
            - `logistics_portal_service.py  [Lines: 116]`
        - **logistics_partners/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 25]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `partner_profile.py  [Lines: 11]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 0]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **warehouse_transfers/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 12]`
            - `views.py  [Lines: 28]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 26]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `transfer_profile.py  [Lines: 18]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 4]`
                - `approval_views.py  [Lines: 15]`
                - `transfer_views.py  [Lines: 17]`
                - `warehouse_transfer_views.py  [Lines: 7]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **views/**
            - `logistics_portal_views.py  [Lines: 12]`
            - `shipment_views.py  [Lines: 86]`
            - `transfer_return_views.py  [Lines: 69]`
        - **shipments/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 12]`
            - `views.py  [Lines: 25]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 29]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `shipment_profile.py  [Lines: 21]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **logistics/**
                    - `logistics_dashboard.html`
                    - `logistics_returns.html`
                    - `warehouse_transfers.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 4]`
                - `management_views.py  [Lines: 22]`
                - `shipment_views.py  [Lines: 7]`
                - `tracking_views.py  [Lines: 16]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
    - **professional_network/**
        - `__init__.py  [Lines: 0]`
        - `apps.py  [Lines: 5]`
        - `conf.py  [Lines: 8]`
        - `urls.py  [Lines: 23]`
        - **migrations/**
            - `0001_initial.py  [Lines: 107]`
            - `0002_initial.py  [Lines: 83]`
            - `0003_remove_professionalmedia_profile_and_more.py  [Lines: 84]`
            - `__init__.py  [Lines: 1]`
        - **search_engine/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 9]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 27]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `search_log.py  [Lines: 10]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **search_engine/**
                    - `directory_home.html`
                    - `search_results.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `search_selectors.py  [Lines: 19]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
                - `search_services.py  [Lines: 12]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `search_views.py  [Lines: 16]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **profiles/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 28]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 10]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 77]`
                - `0002_professionalprofile_approval_status_and_more.py  [Lines: 45]`
                - `0003_professionalprofile_response_sla_and_more.py  [Lines: 38]`
                - `0004_alter_professionalprofile_approval_status.py  [Lines: 18]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 6]`
                - `availability.py  [Lines: 13]`
                - `skill_profile.py  [Lines: 96]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **profiles/**
                    - `create_skill.html`
                    - `manage_schedule.html`
                - **professional_network/**
                    - `service_directory.html`
                    - `service_provider_detail.html`
                    - `service_workspace.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
                - `profile_services.py  [Lines: 23]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 3]`
                - `leave_management.py  [Lines: 13]`
                - `profile_create.py  [Lines: 20]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **models/**
            - `__init__.py  [Lines: 2]`
            - `admin.py  [Lines: 3]`
            - `profiles.py  [Lines: 10]`
            - `service_request.py  [Lines: 32]`
        - **ratings/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 8]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 31]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `review.py  [Lines: 24]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **ratings/**
                    - `review_form.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
                - `rating_services.py  [Lines: 13]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `rating_views.py  [Lines: 18]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **management/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 3]`
            - **commands/**
                - `__init__.py  [Lines: 2]`
                - `import_service_categories.py  [Lines: 213]`
        - **selectors/**
            - `portal_selectors.py  [Lines: 66]`
        - **enquiries/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 8]`
            - `apps.py  [Lines: 6]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 10]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
            - **migrations/**
                - `0001_initial.py  [Lines: 29]`
                - `0002_skillenquiry_booking_date_skillenquiry_booking_slot_and_more.py  [Lines: 43]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
            - **forms/**
                - `__init__.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
            - **models/**
                - `__init__.py  [Lines: 2]`
                - `enquiry.py  [Lines: 29]`
            - **permissions/**
                - `__init__.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **enquiries/**
                    - `inbox.html`
                    - `send_modal.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 0]`
                - `enquiry_selectors.py  [Lines: 10]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
            - **services/**
                - `__init__.py  [Lines: 0]`
                - `enquiry_services.py  [Lines: 7]`
            - **utils/**
                - `__init__.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 0]`
            - **views/**
                - `__init__.py  [Lines: 3]`
                - `inbox_views.py  [Lines: 9]`
                - `send_enquiry.py  [Lines: 13]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **services/**
            - `portal_services.py  [Lines: 154]`
            - `service_ai_helper.py  [Lines: 18]`
        - **serializers/**
            - `__init__.py  [Lines: 1]`
            - `professional_serializer.py  [Lines: 29]`
        - **service_categries/**
            - `__init__.py  [Lines: 0]`
            - `admin.py  [Lines: 23]`
            - `apps.py  [Lines: 7]`
            - `choices.py  [Lines: 0]`
            - `conf.py  [Lines: 8]`
            - `constants.py  [Lines: 0]`
            - `urls.py  [Lines: 11]`
            - **exceptions/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_exceptions.py  [Lines: 0]`
            - **migrations/**
                - `0001_initial.py  [Lines: 55]`
                - `__init__.py  [Lines: 1]`
            - **validators/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_validators.py  [Lines: 0]`
            - **filters/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_filters.py  [Lines: 0]`
            - **forms/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_forms.py  [Lines: 0]`
            - **dtos/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_dtos.py  [Lines: 0]`
            - **tasks/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_tasks.py  [Lines: 0]`
            - **models/**
                - `__init__.py  [Lines: 5]`
                - `service_categries_model.py  [Lines: 58]`
            - **permissions/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_permissions.py  [Lines: 0]`
            - **templates/**
                - `__init__.py  [Lines: 2]`
                - **service_categries/**
                    - `service_categries_dashboard.html`
                    - `service_categries_manage.html`
            - **listeners/**
                - `__init__.py  [Lines: 2]`
            - **managers/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_managers.py  [Lines: 0]`
            - **selectors/**
                - `__init__.py  [Lines: 2]`
                - `service_category_selectors.py  [Lines: 20]`
                - `service_categries_selectors.py  [Lines: 0]`
            - **tests/**
                - `__init__.py  [Lines: 2]`
                - `test_service_categries.py  [Lines: 0]`
            - **services/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_service.py  [Lines: 0]`
            - **utils/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_utils.py  [Lines: 0]`
            - **middleware/**
                - `__init__.py  [Lines: 2]`
            - **signals/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_signals.py  [Lines: 0]`
            - **serializers/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_serializer.py  [Lines: 40]`
            - **views/**
                - `__init__.py  [Lines: 2]`
                - `service_categries_views.py  [Lines: 51]`
            - **interfaces/**
                - `__init__.py  [Lines: 2]`
            - **presenters/**
                - `__init__.py  [Lines: 2]`
        - **views/**
            - `__init__.py  [Lines: 1]`
            - `directory_views.py  [Lines: 129]`
            - `professional_views.py  [Lines: 27]`
            - `service_portal_views.py  [Lines: 13]`
            - `workspace_views.py  [Lines: 110]`
- **cli/**
    - `audit_routes.py  [Lines: 139]`
    - `clean.py  [Lines: 57]`
    - `common.py  [Lines: 41]`
    - `db.py  [Lines: 64]`
    - `dep.py  [Lines: 42]`
    - `fix_val.py  [Lines: 106]`
    - `git_hub.py  [Lines: 215]`
    - `inspect.py  [Lines: 220]`
    - `opener.py  [Lines: 63]`
    - `run.py  [Lines: 44]`
    - `smart_dump.py  [Lines: 84]`
    - `sync_admin.py  [Lines: 72]`
    - `sync_all.py  [Lines: 38]`
    - `sync_apps.py  [Lines: 72]`
    - `sync_conf.py  [Lines: 99]`
    - `sync_init.py  [Lines: 113]`
    - `sync_menus.py  [Lines: 58]`
    - `sync_tests.py  [Lines: 17]`
    - `sync_urls.py  [Lines: 118]`
    - `test.py  [Lines: 42]`
- **settings/**
    - `__init__.py  [Lines: 0]`
    - `base.py  [Lines: 98]`
    - `local.py  [Lines: 52]`
    - `production.py  [Lines: 70]`
    - `testing.py  [Lines: 0]`
- **media/**
    - **professionals/**
        - **stories/**
            - `django-cloud-engineer-story.png`
            - `electrical-inverter-specialist-story.png`
        - **events/**
            - `django-cloud-engineer-event.png`
            - `electrical-inverter-specialist-event.png`
        - **media/**
            - `django-cloud-engineer-sample.png`
            - `electrical-inverter-specialist-sample.png`
    - **services/**
        - **galleries/**
            - `svc_1.jpg`
            - `svc_10.jpg`
            - `svc_11.jpg`
            - `svc_12.jpg`
            - `svc_13.jpg`
            - `svc_14.jpg`
            - `svc_17.jpg`
            - `svc_18.jpg`
            - `svc_19.jpg`
            - `svc_2.jpg`
            - `svc_3.jpg`
            - `svc_4.jpg`
            - `svc_5.jpg`
            - `svc_6.jpg`
            - `svc_7.jpg`
            - `svc_8.jpg`
            - `svc_9.jpg`
    - **catalogues/**
        - **3d/**
            - `bottle.glb`
            - `camera.glb`
            - `chair.glb`
            - `glasses.glb`
            - `helmet.glb`
            - `lantern.glb`
        - **photos/**
            - `mrc-chair-002_deg0.jpg`
            - `mrc-chair-002_deg180.jpg`
            - `mrc-chair-002_deg270.jpg`
            - `mrc-chair-002_deg90.jpg`
            - `mrc-elec-001_deg0.jpg`
            - `mrc-elec-001_deg180.jpg`
            - `mrc-elec-001_deg270.jpg`
            - `mrc-elec-001_deg90.jpg`
            - `mrc-laser-003_deg0.jpg`
            - `mrc-laser-003_deg180.jpg`
            - `mrc-laser-003_deg270.jpg`
            - `mrc-laser-003_deg90.jpg`
            - `mrc-mach-001_deg0.jpg`
            - `mrc-mach-001_deg180.jpg`
            - `mrc-mach-001_deg270.jpg`
            - `mrc-mach-001_deg90.jpg`
            - `mrc-pack-001_deg0.jpg`
            - `mrc-pack-001_deg180.jpg`
            - `mrc-pack-001_deg270.jpg`
            - `mrc-pack-001_deg90.jpg`
            - `mrc-ship-001_deg0.jpg`
            - `mrc-ship-001_deg180.jpg`
            - `mrc-ship-001_deg270.jpg`
            - `mrc-ship-001_deg90.jpg`
            - `mrc-solr-001_deg0.jpg`
            - `mrc-solr-001_deg180.jpg`
            - `mrc-solr-001_deg270.jpg`
            - `mrc-solr-001_deg90.jpg`
            - `mrc-text-001_deg0.jpg`
            - `mrc-text-001_deg180.jpg`
            - `mrc-text-001_deg270.jpg`
            - `mrc-text-001_deg90.jpg`
            - `mrc-tool-001_deg0.jpg`
            - `mrc-tool-001_deg180.jpg`
            - `mrc-tool-001_deg270.jpg`
            - `mrc-tool-001_deg90.jpg`
            - `slr-appl-001_deg0.jpg`
            - `slr-appl-001_deg180.jpg`
            - `slr-appl-001_deg270.jpg`
            - `slr-appl-001_deg90.jpg`
            - `slr-bag-003_deg0.jpg`
            - `slr-bag-003_deg180.jpg`
            - `slr-bag-003_deg270.jpg`
            - `slr-bag-003_deg90.jpg`
            - `slr-cam-006_deg0.jpg`
            - `slr-cam-006_deg180.jpg`
            - `slr-cam-006_deg270.jpg`
            - `slr-cam-006_deg90.jpg`
            - `slr-elec-001_deg0.jpg`
            - `slr-elec-001_deg180.jpg`
            - `slr-elec-001_deg270.jpg`
            - `slr-elec-001_deg90.jpg`
            - `slr-fash-001_deg0.jpg`
            - `slr-fash-001_deg180.jpg`
            - `slr-fash-001_deg270.jpg`
            - `slr-fash-001_deg90.jpg`
            - `slr-food-001_deg0.jpg`
            - `slr-food-001_deg180.jpg`
            - `slr-food-001_deg270.jpg`
            - `slr-food-001_deg90.jpg`
            - `slr-home-001_deg0.jpg`
            - `slr-home-001_deg180.jpg`
            - `slr-home-001_deg270.jpg`
            - `slr-home-001_deg90.jpg`
            - `slr-lamp-004_deg0.jpg`
            - `slr-lamp-004_deg180.jpg`
            - `slr-lamp-004_deg270.jpg`
            - `slr-lamp-004_deg90.jpg`
            - `slr-saffron-005_deg0.jpg`
            - `slr-saffron-005_deg180.jpg`
            - `slr-saffron-005_deg270.jpg`
            - `slr-saffron-005_deg90.jpg`
            - `slr-silk-007_deg0.jpg`
            - `slr-silk-007_deg180.jpg`
            - `slr-silk-007_deg270.jpg`
            - `slr-silk-007_deg90.jpg`
- **logs/**
    - `sync_urls_audit.json`

=== 2. FULL PATH VIEWS ===
/home/ubuntu/django_python/, json, urllib.request, urllib.parse, io
/home/ubuntu/django_python/.env.example
/home/ubuntu/django_python/.gitignore
/home/ubuntu/django_python/README.md
/home/ubuntu/django_python/SECURITY.md
/home/ubuntu/django_python/admin.py
/home/ubuntu/django_python/apps/__init__.py
/home/ubuntu/django_python/apps/catalogs/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/admin.py
/home/ubuntu/django_python/apps/catalogs/attributes/apps.py
/home/ubuntu/django_python/apps/catalogs/attributes/choices.py
/home/ubuntu/django_python/apps/catalogs/attributes/conf.py
/home/ubuntu/django_python/apps/catalogs/attributes/constants.py
/home/ubuntu/django_python/apps/catalogs/attributes/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/forms/attribute_forms.py
/home/ubuntu/django_python/apps/catalogs/attributes/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/management/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/management/commands/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/management/commands/seed_worldwide_attributes.py
/home/ubuntu/django_python/apps/catalogs/attributes/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/attributes/migrations/0002_attributeprofile_category_and_more.py
/home/ubuntu/django_python/apps/catalogs/attributes/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/models/attribute_profile.py
/home/ubuntu/django_python/apps/catalogs/attributes/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/selectors/attribute_selectors.py
/home/ubuntu/django_python/apps/catalogs/attributes/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/serializers/attribute_serializer.py
/home/ubuntu/django_python/apps/catalogs/attributes/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/services/attribute_service.py
/home/ubuntu/django_python/apps/catalogs/attributes/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/templates/attributes/attribute_list.html
/home/ubuntu/django_python/apps/catalogs/attributes/templates/catalogs/attributes/attribute_list.html
/home/ubuntu/django_python/apps/catalogs/attributes/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/urls.py
/home/ubuntu/django_python/apps/catalogs/attributes/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/validators/attribute_validators.py
/home/ubuntu/django_python/apps/catalogs/attributes/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/attributes/views/attribute_views.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/admin.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/apps.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/choices.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/conf.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/constants.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/dtos/bundles_kits_dtos.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/forms/bundle_kit_forms.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/migrations/0002_bundlekitprofile_catalogues_and_more.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/models/bundle_kit_profile.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/selectors/bundle_kit_selectors.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/serializers/bundle_kit_serializer.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/services/bundle_kit_service.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/templates/bundles_kits/bundle_kit_list.html
/home/ubuntu/django_python/apps/catalogs/bundles_kits/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/urls.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/validators/bundle_kit_validators.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/bundles_kits/views/bundle_kit_views.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/admin.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/apps.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/choices.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/conf.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/constants.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/dtos/catalog_media_dtos.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/forms/catalog_media_forms.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/migrations/0002_alter_catalogmediaprofile_options_and_more.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/models/catalog_media_profile.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/selectors/catalog_media_selectors.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/serializers/catalog_media_serializer.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/services/catalog_media_service.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/templates/catalog_medias/catalog_media_list.html
/home/ubuntu/django_python/apps/catalogs/catalog_medias/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/urls.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/validators/catalog_media_validators.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_medias/views/catalog_media_views.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/admin.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/apps.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/choices.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/conf.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/constants.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/dtos/catalog_status_dtos.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/forms/catalog_status_forms.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/models/catalog_status_profile.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/selectors/catalog_status_selectors.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/serializers/catalog_status_serializer.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/services/catalog_status_service.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/templates/catalog_statuses/catalog_status_list.html
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/urls.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/validators/catalog_status_validators.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_statuses/views/catalog_status_views.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/admin.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/apps.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/conf.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/forms/catalog_wishlist_forms.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/migrations/0002_catalogwishlistprofile_catalogue_and_more.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/models/catalog_wishlist_profile.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/selectors/catalog_wishlist_selectors.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/serializers/catalog_wishlist_serializer.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/services/catalog_wishlist_service.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/templates/catalog_wishlist/catalog_wishlist_list.html
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/urls.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/validators/catalog_wishlist_validators.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/catalog_wishlist/views/catalog_wishlist_views.py
/home/ubuntu/django_python/apps/catalogs/categories/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/admin.py
/home/ubuntu/django_python/apps/catalogs/categories/apps.py
/home/ubuntu/django_python/apps/catalogs/categories/choices.py
/home/ubuntu/django_python/apps/catalogs/categories/conf.py
/home/ubuntu/django_python/apps/catalogs/categories/constants.py
/home/ubuntu/django_python/apps/catalogs/categories/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/forms/category_forms.py
/home/ubuntu/django_python/apps/catalogs/categories/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/management/commands/import_google_taxonomy.py
/home/ubuntu/django_python/apps/catalogs/categories/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/categories/migrations/0002_categoryprofile_google_taxonomy_id_and_more.py
/home/ubuntu/django_python/apps/catalogs/categories/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/models/category_profile.py
/home/ubuntu/django_python/apps/catalogs/categories/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/selectors/category_selectors.py
/home/ubuntu/django_python/apps/catalogs/categories/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/serializers/category_serializer.py
/home/ubuntu/django_python/apps/catalogs/categories/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/services/category_service.py
/home/ubuntu/django_python/apps/catalogs/categories/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/templates/categories/category_list.html
/home/ubuntu/django_python/apps/catalogs/categories/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/urls.py
/home/ubuntu/django_python/apps/catalogs/categories/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/validators/category_validators.py
/home/ubuntu/django_python/apps/catalogs/categories/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/categories/views/category_views.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/admin.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/apps.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/choices.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/conf.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/constants.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/dtos/core_catalog_dtos.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/forms/core_catalog_forms.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/management/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/management/commands/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/management/commands/reset_and_seed_all.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/management/commands/sync_external_catalogues.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/migrations/0002_corecatalogprofile_base_price_and_more.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/migrations/0003_alter_corecatalogprofile_options_and_more.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/migrations/0004_corecatalogprofile_certifications_and_more.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/migrations/0005_alter_corecatalogprofile_approval_status.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/models/core_catalog_models.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/selectors/catalogue_portal_selectors.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/selectors/core_catalog_selectors.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/serializers/core_catalog_serializer.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/ai_catalogue_analyzer.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/buyer_action_service.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/catalogue_onboarding_service.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/catalogue_portal_service.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/core_catalog_service.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/delivery_coverage_service.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/india_locations.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/marketplace_tier_service.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/pricing_calculator_service.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/services/workspace_extras_service.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/catalogs/catalogue_detail.html
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/catalogs/catalogue_marketplace.html
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/catalogs/catalogue_workspace.html
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/catalogs/configure_catalogue_pricing.html
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/catalogs/manage_bundles.html
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/catalogs/manage_catalogue_details.html
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/catalogs/manage_categories.html
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/catalogs/my_wishlist.html
/home/ubuntu/django_python/apps/catalogs/core_catalogs/templates/catalogs/product_list.html
/home/ubuntu/django_python/apps/catalogs/core_catalogs/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/urls.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/validators/core_catalog_validators.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/views/action_portal_views.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/views/catalogue_portal_views.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/views/core_catalog_views.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/views/management_portal_views.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/views/marketplace_portal_views.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/views/onboarding_api_views.py
/home/ubuntu/django_python/apps/catalogs/core_catalogs/views/workspace_portal_views.py
/home/ubuntu/django_python/apps/catalogs/inventories/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/admin.py
/home/ubuntu/django_python/apps/catalogs/inventories/apps.py
/home/ubuntu/django_python/apps/catalogs/inventories/choices.py
/home/ubuntu/django_python/apps/catalogs/inventories/conf.py
/home/ubuntu/django_python/apps/catalogs/inventories/constants.py
/home/ubuntu/django_python/apps/catalogs/inventories/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/dtos/inventory_dtos.py
/home/ubuntu/django_python/apps/catalogs/inventories/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/forms/inventory_forms.py
/home/ubuntu/django_python/apps/catalogs/inventories/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/inventories/migrations/0002_inventoryprofile_owner_inventoryprofile_product.py
/home/ubuntu/django_python/apps/catalogs/inventories/migrations/0003_remove_inventoryprofile_product_and_more.py
/home/ubuntu/django_python/apps/catalogs/inventories/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/models/inventory_profile.py
/home/ubuntu/django_python/apps/catalogs/inventories/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/selectors/inventory_selectors.py
/home/ubuntu/django_python/apps/catalogs/inventories/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/serializers/inventory_serializer.py
/home/ubuntu/django_python/apps/catalogs/inventories/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/services/inventory_service.py
/home/ubuntu/django_python/apps/catalogs/inventories/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/templates/inventories/inventory_list.html
/home/ubuntu/django_python/apps/catalogs/inventories/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/urls.py
/home/ubuntu/django_python/apps/catalogs/inventories/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/validators/inventory_validators.py
/home/ubuntu/django_python/apps/catalogs/inventories/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/inventories/views/inventory_views.py
/home/ubuntu/django_python/apps/catalogs/management/__init__.py
/home/ubuntu/django_python/apps/catalogs/management/commands/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/admin.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/apps.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/conf.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/forms/pricing_extra_forms.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/models/pricing_extra_profile.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/selectors/pricing_extra_selectors.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/serializers/pricing_extra_serializer.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/services/pricing_extra_service.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/templates/pricing_extras/pricing_extra_list.html
/home/ubuntu/django_python/apps/catalogs/pricing_extras/urls.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/validators/pricing_extra_validators.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_extras/views/pricing_extra_views.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/admin.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/apps.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/choices.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/conf.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/constants.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/dtos/pricing_dtos.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/forms/pricing_tier_forms.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/migrations/0002_alter_pricingtierprofile_options_and_more.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/models/pricing_tier_profile.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/selectors/pricing_tier_selectors.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/serializers/pricing_tier_serializer.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/services/pricing_tier_service.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/templates/pricing_tiers/pricing_tier_list.html
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/urls.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/validators/pricing_tier_validators.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/pricing_tiers/views/pricing_tier_views.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/admin.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/apps.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/choices.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/conf.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/constants.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/dtos/reviews_ratings_dtos.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/forms/review_rating_forms.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/migrations/0002_reviewratingprofile_catalogue_and_more.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/models/review_rating_profile.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/selectors/review_rating_selectors.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/serializers/review_rating_serializer.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/services/review_rating_service.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/templates/reviews_ratings/review_rating_list.html
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/urls.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/validators/review_rating_validators.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/reviews_ratings/views/review_rating_views.py
/home/ubuntu/django_python/apps/catalogs/search_filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/admin.py
/home/ubuntu/django_python/apps/catalogs/search_filters/apps.py
/home/ubuntu/django_python/apps/catalogs/search_filters/choices.py
/home/ubuntu/django_python/apps/catalogs/search_filters/conf.py
/home/ubuntu/django_python/apps/catalogs/search_filters/constants.py
/home/ubuntu/django_python/apps/catalogs/search_filters/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/dtos/search_filters_dtos.py
/home/ubuntu/django_python/apps/catalogs/search_filters/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/forms/search_filter_forms.py
/home/ubuntu/django_python/apps/catalogs/search_filters/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/search_filters/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/models/search_filter_profile.py
/home/ubuntu/django_python/apps/catalogs/search_filters/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/selectors/search_filter_selectors.py
/home/ubuntu/django_python/apps/catalogs/search_filters/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/serializers/search_filter_serializer.py
/home/ubuntu/django_python/apps/catalogs/search_filters/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/services/search_filter_service.py
/home/ubuntu/django_python/apps/catalogs/search_filters/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/templates/search_filters/search_filter_list.html
/home/ubuntu/django_python/apps/catalogs/search_filters/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/urls.py
/home/ubuntu/django_python/apps/catalogs/search_filters/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/validators/search_filter_validators.py
/home/ubuntu/django_python/apps/catalogs/search_filters/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/search_filters/views/search_filter_views.py
/home/ubuntu/django_python/apps/catalogs/specifications/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/admin.py
/home/ubuntu/django_python/apps/catalogs/specifications/apps.py
/home/ubuntu/django_python/apps/catalogs/specifications/choices.py
/home/ubuntu/django_python/apps/catalogs/specifications/conf.py
/home/ubuntu/django_python/apps/catalogs/specifications/constants.py
/home/ubuntu/django_python/apps/catalogs/specifications/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/dtos/specifications_dtos.py
/home/ubuntu/django_python/apps/catalogs/specifications/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/forms/specification_forms.py
/home/ubuntu/django_python/apps/catalogs/specifications/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/specifications/migrations/0002_alter_specificationprofile_options_and_more.py
/home/ubuntu/django_python/apps/catalogs/specifications/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/models/specification_profile.py
/home/ubuntu/django_python/apps/catalogs/specifications/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/selectors/specification_selectors.py
/home/ubuntu/django_python/apps/catalogs/specifications/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/serializers/specification_serializer.py
/home/ubuntu/django_python/apps/catalogs/specifications/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/services/specification_service.py
/home/ubuntu/django_python/apps/catalogs/specifications/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/templates/specifications/specification_list.html
/home/ubuntu/django_python/apps/catalogs/specifications/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/urls.py
/home/ubuntu/django_python/apps/catalogs/specifications/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/validators/specification_validators.py
/home/ubuntu/django_python/apps/catalogs/specifications/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/specifications/views/specification_views.py
/home/ubuntu/django_python/apps/catalogs/urls.py
/home/ubuntu/django_python/apps/catalogs/variants/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/admin.py
/home/ubuntu/django_python/apps/catalogs/variants/apps.py
/home/ubuntu/django_python/apps/catalogs/variants/choices.py
/home/ubuntu/django_python/apps/catalogs/variants/conf.py
/home/ubuntu/django_python/apps/catalogs/variants/constants.py
/home/ubuntu/django_python/apps/catalogs/variants/dtos/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/exceptions/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/filters/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/forms/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/forms/variant_forms.py
/home/ubuntu/django_python/apps/catalogs/variants/interfaces/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/listeners/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/managers/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/middleware/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/migrations/0001_initial.py
/home/ubuntu/django_python/apps/catalogs/variants/migrations/0002_remove_catalogvariantprofile_price_and_more.py
/home/ubuntu/django_python/apps/catalogs/variants/migrations/0003_catalogvariantprofile_attributes_json_and_more.py
/home/ubuntu/django_python/apps/catalogs/variants/migrations/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/models/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/models/variant_profile.py
/home/ubuntu/django_python/apps/catalogs/variants/permissions/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/presenters/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/selectors/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/selectors/variant_selectors.py
/home/ubuntu/django_python/apps/catalogs/variants/serializers/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/serializers/variant_serializer.py
/home/ubuntu/django_python/apps/catalogs/variants/services/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/services/variant_service.py
/home/ubuntu/django_python/apps/catalogs/variants/signals/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/tasks/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/templates/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/templates/variants/variant_list.html
/home/ubuntu/django_python/apps/catalogs/variants/tests/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/urls.py
/home/ubuntu/django_python/apps/catalogs/variants/utils/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/validators/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/validators/variant_validators.py
/home/ubuntu/django_python/apps/catalogs/variants/views/__init__.py
/home/ubuntu/django_python/apps/catalogs/variants/views/variant_views.py
/home/ubuntu/django_python/apps/common/__init__.py
/home/ubuntu/django_python/apps/common/address.py
/home/ubuntu/django_python/apps/common/admin.py
/home/ubuntu/django_python/apps/common/apps.py
/home/ubuntu/django_python/apps/common/auth_views.py
/home/ubuntu/django_python/apps/common/choices.py
/home/ubuntu/django_python/apps/common/conf.py
/home/ubuntu/django_python/apps/common/location_service.py
/home/ubuntu/django_python/apps/common/management/__init__.py
/home/ubuntu/django_python/apps/common/management/commands/__init__.py
/home/ubuntu/django_python/apps/common/management/commands/reset_and_seed_fresh.py
/home/ubuntu/django_python/apps/common/management/commands/seed_demo_data.py
/home/ubuntu/django_python/apps/common/migrations/0001_initial.py
/home/ubuntu/django_python/apps/common/migrations/__init__.py
/home/ubuntu/django_python/apps/common/models.py
/home/ubuntu/django_python/apps/common/serializer.py
/home/ubuntu/django_python/apps/common/services/__init__.py
/home/ubuntu/django_python/apps/common/services/approval_workflow_service.py
/home/ubuntu/django_python/apps/common/tests.py
/home/ubuntu/django_python/apps/common/urls.py
/home/ubuntu/django_python/apps/common/views.py
/home/ubuntu/django_python/apps/customer_supports/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/admin.py
/home/ubuntu/django_python/apps/customer_supports/faqs/apps.py
/home/ubuntu/django_python/apps/customer_supports/faqs/choices.py
/home/ubuntu/django_python/apps/customer_supports/faqs/conf.py
/home/ubuntu/django_python/apps/customer_supports/faqs/dtos/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/exceptions/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/filters/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/forms/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/forms/faq_form.py
/home/ubuntu/django_python/apps/customer_supports/faqs/interfaces/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/listeners/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/managers/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/middleware/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/migrations/0001_initial.py
/home/ubuntu/django_python/apps/customer_supports/faqs/migrations/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/models/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/models/faq_profile.py
/home/ubuntu/django_python/apps/customer_supports/faqs/permissions/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/presenters/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/selectors/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/serializers/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/services/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/signals/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/tasks/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/templates/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/templates/customer_supports/support_portal.html
/home/ubuntu/django_python/apps/customer_supports/faqs/templates/faqs/faq_form.html
/home/ubuntu/django_python/apps/customer_supports/faqs/templates/faqs/faq_list.html
/home/ubuntu/django_python/apps/customer_supports/faqs/tests/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/urls.py
/home/ubuntu/django_python/apps/customer_supports/faqs/utils/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/validators/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/views/__init__.py
/home/ubuntu/django_python/apps/customer_supports/faqs/views/faq_views.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/admin.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/apps.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/choices.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/conf.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/constants.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/dtos/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/exceptions/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/filters/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/forms/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/forms/ticket_form.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/interfaces/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/listeners/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/managers/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/middleware/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/migrations/0001_initial.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/migrations/0002_initial.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/migrations/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/models/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/models/ticket_profile.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/permissions/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/presenters/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/selectors/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/serializers/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/services/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/signals/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/tasks/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/templates/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/templates/helpdesk_tickets/ticket_form.html
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/templates/helpdesk_tickets/ticket_list.html
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/tests/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/urls.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/utils/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/validators/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/views/__init__.py
/home/ubuntu/django_python/apps/customer_supports/helpdesk_tickets/views/ticket_views.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/admin.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/apps.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/choices.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/conf.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/constants.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/consumers.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/dtos/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/exceptions/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/filters/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/forms/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/forms/chat_form.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/interfaces/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/listeners/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/managers/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/middleware/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/migrations/0001_initial.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/migrations/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/models/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/models/chat_profile.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/permissions/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/presenters/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/selectors/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/serializers/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/services/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/signals/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/tasks/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/templates/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/templates/live_chats/room.html
/home/ubuntu/django_python/apps/customer_supports/live_chats/tests/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/urls.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/utils/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/validators/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/views/__init__.py
/home/ubuntu/django_python/apps/customer_supports/live_chats/views/chat_views.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/admin.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/apps.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/choices.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/conf.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/constants.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/dtos/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/exceptions/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/filters/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/forms/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/forms/refund_form.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/interfaces/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/listeners/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/managers/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/middleware/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/migrations/0001_initial.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/migrations/0002_initial.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/migrations/0003_returnrefundprofile_admin_notes_and_more.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/migrations/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/models/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/models/refund_profile.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/permissions/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/presenters/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/selectors/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/serializers/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/services/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/signals/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/tasks/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/templates/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/templates/return_refunds/refund_form.html
/home/ubuntu/django_python/apps/customer_supports/return_refunds/templates/return_refunds/refund_list.html
/home/ubuntu/django_python/apps/customer_supports/return_refunds/tests/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/urls.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/utils/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/validators/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/views/__init__.py
/home/ubuntu/django_python/apps/customer_supports/return_refunds/views/refund_views.py
/home/ubuntu/django_python/apps/customer_supports/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/customer_supports/selectors/support_portal_selectors.py
/home/ubuntu/django_python/apps/customer_supports/services/support_portal_service.py
/home/ubuntu/django_python/apps/customer_supports/urls.py
/home/ubuntu/django_python/apps/customer_supports/views/support_portal_views.py
/home/ubuntu/django_python/apps/finances/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/admin.py
/home/ubuntu/django_python/apps/finances/bank_accounts/apps.py
/home/ubuntu/django_python/apps/finances/bank_accounts/choices.py
/home/ubuntu/django_python/apps/finances/bank_accounts/conf.py
/home/ubuntu/django_python/apps/finances/bank_accounts/constants.py
/home/ubuntu/django_python/apps/finances/bank_accounts/dtos/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/exceptions/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/filters/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/forms/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/interfaces/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/listeners/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/managers/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/middleware/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/migrations/0001_initial.py
/home/ubuntu/django_python/apps/finances/bank_accounts/migrations/0002_initial.py
/home/ubuntu/django_python/apps/finances/bank_accounts/migrations/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/models/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/models/bank_account_profile.py
/home/ubuntu/django_python/apps/finances/bank_accounts/permissions/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/presenters/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/selectors/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/serializers/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/serializers/bank_account_serializer.py
/home/ubuntu/django_python/apps/finances/bank_accounts/services/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/signals/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/tasks/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/templates/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/tests/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/urls.py
/home/ubuntu/django_python/apps/finances/bank_accounts/utils/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/validators/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/views/__init__.py
/home/ubuntu/django_python/apps/finances/bank_accounts/views/bank_account_views.py
/home/ubuntu/django_python/apps/finances/commissions/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/admin.py
/home/ubuntu/django_python/apps/finances/commissions/apps.py
/home/ubuntu/django_python/apps/finances/commissions/choices.py
/home/ubuntu/django_python/apps/finances/commissions/conf.py
/home/ubuntu/django_python/apps/finances/commissions/constants.py
/home/ubuntu/django_python/apps/finances/commissions/dtos/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/exceptions/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/filters/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/forms/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/interfaces/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/listeners/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/managers/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/middleware/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/migrations/0001_initial.py
/home/ubuntu/django_python/apps/finances/commissions/migrations/0002_initial.py
/home/ubuntu/django_python/apps/finances/commissions/migrations/0003_commissionprofile_order_ref_and_more.py
/home/ubuntu/django_python/apps/finances/commissions/migrations/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/models/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/models/commission_profile.py
/home/ubuntu/django_python/apps/finances/commissions/permissions/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/presenters/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/selectors/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/serializers/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/services/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/services/commission_split_service.py
/home/ubuntu/django_python/apps/finances/commissions/signals/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/tasks/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/templates/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/tests/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/utils/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/validators/__init__.py
/home/ubuntu/django_python/apps/finances/commissions/views/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/admin.py
/home/ubuntu/django_python/apps/finances/payment_gateways/apps.py
/home/ubuntu/django_python/apps/finances/payment_gateways/choices.py
/home/ubuntu/django_python/apps/finances/payment_gateways/conf.py
/home/ubuntu/django_python/apps/finances/payment_gateways/constants.py
/home/ubuntu/django_python/apps/finances/payment_gateways/dtos/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/exceptions/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/filters/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/forms/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/interfaces/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/listeners/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/managers/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/middleware/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/migrations/0001_initial.py
/home/ubuntu/django_python/apps/finances/payment_gateways/migrations/0002_remove_paymentgatewayconfig_api_key_and_more.py
/home/ubuntu/django_python/apps/finances/payment_gateways/migrations/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/models/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/models/gateway_profile.py
/home/ubuntu/django_python/apps/finances/payment_gateways/permissions/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/presenters/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/selectors/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/serializers/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/serializers/gateway_serializer.py
/home/ubuntu/django_python/apps/finances/payment_gateways/services/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/services/escrow_service.py
/home/ubuntu/django_python/apps/finances/payment_gateways/services/gateway_service.py
/home/ubuntu/django_python/apps/finances/payment_gateways/services/razorpay_service.py
/home/ubuntu/django_python/apps/finances/payment_gateways/signals/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/tasks/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/templates/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/templates/finances/bank_accounts.html
/home/ubuntu/django_python/apps/finances/payment_gateways/templates/finances/escrow_dashboard.html
/home/ubuntu/django_python/apps/finances/payment_gateways/templates/finances/gst_invoice_print.html
/home/ubuntu/django_python/apps/finances/payment_gateways/templates/finances/gst_invoices.html
/home/ubuntu/django_python/apps/finances/payment_gateways/templates/finances/loyalty_wallet.html
/home/ubuntu/django_python/apps/finances/payment_gateways/templates/finances/payouts_portal.html
/home/ubuntu/django_python/apps/finances/payment_gateways/tests/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/urls.py
/home/ubuntu/django_python/apps/finances/payment_gateways/utils/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/validators/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/views/__init__.py
/home/ubuntu/django_python/apps/finances/payment_gateways/views/gateway_views.py
/home/ubuntu/django_python/apps/finances/payouts/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/admin.py
/home/ubuntu/django_python/apps/finances/payouts/apps.py
/home/ubuntu/django_python/apps/finances/payouts/choices.py
/home/ubuntu/django_python/apps/finances/payouts/conf.py
/home/ubuntu/django_python/apps/finances/payouts/constants.py
/home/ubuntu/django_python/apps/finances/payouts/dtos/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/exceptions/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/filters/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/forms/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/interfaces/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/listeners/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/managers/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/middleware/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/migrations/0001_initial.py
/home/ubuntu/django_python/apps/finances/payouts/migrations/0002_initial.py
/home/ubuntu/django_python/apps/finances/payouts/migrations/0003_loyaltywallet_wallettransaction.py
/home/ubuntu/django_python/apps/finances/payouts/migrations/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/models/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/models/payout_profile.py
/home/ubuntu/django_python/apps/finances/payouts/permissions/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/presenters/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/selectors/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/serializers/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/serializers/payout_serializer.py
/home/ubuntu/django_python/apps/finances/payouts/services/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/services/payout_service.py
/home/ubuntu/django_python/apps/finances/payouts/signals/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/tasks/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/templates/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/tests/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/urls.py
/home/ubuntu/django_python/apps/finances/payouts/utils/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/validators/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/views/__init__.py
/home/ubuntu/django_python/apps/finances/payouts/views/payout_views.py
/home/ubuntu/django_python/apps/finances/selectors/finance_portal_selectors.py
/home/ubuntu/django_python/apps/finances/selectors/small_selectors.py
/home/ubuntu/django_python/apps/finances/services/finance_portal_service.py
/home/ubuntu/django_python/apps/finances/taxes/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/admin.py
/home/ubuntu/django_python/apps/finances/taxes/apps.py
/home/ubuntu/django_python/apps/finances/taxes/choices.py
/home/ubuntu/django_python/apps/finances/taxes/conf.py
/home/ubuntu/django_python/apps/finances/taxes/constants.py
/home/ubuntu/django_python/apps/finances/taxes/dtos/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/exceptions/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/filters/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/forms/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/interfaces/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/listeners/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/managers/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/middleware/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/migrations/0001_initial.py
/home/ubuntu/django_python/apps/finances/taxes/migrations/0002_inhousegstinvoice.py
/home/ubuntu/django_python/apps/finances/taxes/migrations/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/models/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/models/tax_profile.py
/home/ubuntu/django_python/apps/finances/taxes/permissions/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/presenters/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/selectors/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/serializers/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/serializers/tax_serializer.py
/home/ubuntu/django_python/apps/finances/taxes/services/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/services/gst_invoice_service.py
/home/ubuntu/django_python/apps/finances/taxes/services/tax_service.py
/home/ubuntu/django_python/apps/finances/taxes/signals/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/tasks/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/templates/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/tests/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/urls.py
/home/ubuntu/django_python/apps/finances/taxes/utils/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/validators/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/views/__init__.py
/home/ubuntu/django_python/apps/finances/taxes/views/tax_views.py
/home/ubuntu/django_python/apps/finances/urls.py
/home/ubuntu/django_python/apps/finances/views/escrow_bank_views.py
/home/ubuntu/django_python/apps/finances/views/finance_portal_views.py
/home/ubuntu/django_python/apps/finances/views/gst_invoice_views.py
/home/ubuntu/django_python/apps/finances/views/payout_wallet_views.py
/home/ubuntu/django_python/apps/logistics/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/admin.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/apps.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/choices.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/conf.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/constants.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/dtos/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/exceptions/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/filters/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/forms/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/interfaces/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/listeners/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/managers/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/middleware/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/migrations/0001_initial.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/migrations/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/models/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/models/partner_profile.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/permissions/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/presenters/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/selectors/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/serializers/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/services/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/signals/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/tasks/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/templates/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/tests/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/utils/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/validators/__init__.py
/home/ubuntu/django_python/apps/logistics/logistics_partners/views/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/admin.py
/home/ubuntu/django_python/apps/logistics/returns/apps.py
/home/ubuntu/django_python/apps/logistics/returns/choices.py
/home/ubuntu/django_python/apps/logistics/returns/conf.py
/home/ubuntu/django_python/apps/logistics/returns/constants.py
/home/ubuntu/django_python/apps/logistics/returns/dtos/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/exceptions/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/filters/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/forms/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/interfaces/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/listeners/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/managers/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/middleware/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/migrations/0001_initial.py
/home/ubuntu/django_python/apps/logistics/returns/migrations/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/models/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/models/return_profile.py
/home/ubuntu/django_python/apps/logistics/returns/permissions/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/presenters/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/selectors/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/serializers/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/services/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/signals/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/tasks/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/templates/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/tests/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/utils/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/validators/__init__.py
/home/ubuntu/django_python/apps/logistics/returns/views/__init__.py
/home/ubuntu/django_python/apps/logistics/selectors/logistics_portal_selectors.py
/home/ubuntu/django_python/apps/logistics/services/courier_simulator_service.py
/home/ubuntu/django_python/apps/logistics/services/logistics_portal_service.py
/home/ubuntu/django_python/apps/logistics/shipments/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/admin.py
/home/ubuntu/django_python/apps/logistics/shipments/apps.py
/home/ubuntu/django_python/apps/logistics/shipments/choices.py
/home/ubuntu/django_python/apps/logistics/shipments/conf.py
/home/ubuntu/django_python/apps/logistics/shipments/constants.py
/home/ubuntu/django_python/apps/logistics/shipments/dtos/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/exceptions/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/filters/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/forms/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/interfaces/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/listeners/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/managers/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/middleware/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/migrations/0001_initial.py
/home/ubuntu/django_python/apps/logistics/shipments/migrations/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/models/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/models/shipment_profile.py
/home/ubuntu/django_python/apps/logistics/shipments/permissions/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/presenters/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/selectors/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/serializers/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/services/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/signals/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/tasks/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/templates/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/templates/logistics/logistics_dashboard.html
/home/ubuntu/django_python/apps/logistics/shipments/templates/logistics/logistics_returns.html
/home/ubuntu/django_python/apps/logistics/shipments/templates/logistics/warehouse_transfers.html
/home/ubuntu/django_python/apps/logistics/shipments/tests/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/urls.py
/home/ubuntu/django_python/apps/logistics/shipments/utils/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/validators/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/views.py
/home/ubuntu/django_python/apps/logistics/shipments/views/__init__.py
/home/ubuntu/django_python/apps/logistics/shipments/views/management_views.py
/home/ubuntu/django_python/apps/logistics/shipments/views/shipment_views.py
/home/ubuntu/django_python/apps/logistics/shipments/views/tracking_views.py
/home/ubuntu/django_python/apps/logistics/urls.py
/home/ubuntu/django_python/apps/logistics/views/logistics_portal_views.py
/home/ubuntu/django_python/apps/logistics/views/shipment_views.py
/home/ubuntu/django_python/apps/logistics/views/transfer_return_views.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/admin.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/apps.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/choices.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/conf.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/constants.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/dtos/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/exceptions/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/filters/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/forms/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/interfaces/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/listeners/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/managers/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/middleware/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/migrations/0001_initial.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/migrations/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/models/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/models/transfer_profile.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/permissions/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/presenters/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/selectors/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/serializers/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/services/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/signals/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/tasks/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/templates/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/tests/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/urls.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/utils/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/validators/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/views.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/views/__init__.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/views/approval_views.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/views/transfer_views.py
/home/ubuntu/django_python/apps/logistics/warehouse_transfers/views/warehouse_transfer_views.py
/home/ubuntu/django_python/apps/marketing_leads/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/admin.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/apps.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/choices.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/conf.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/constants.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/dtos/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/exceptions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/filters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/forms/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/interfaces/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/listeners/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/managers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/middleware/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/migrations/0001_initial.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/migrations/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/models/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/models/campaign_profile.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/permissions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/presenters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/selectors/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/serializers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/services/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/signals/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/tasks/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/templates/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/tests/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/utils/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/validators/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/ads_campaigns/views/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/admin.py
/home/ubuntu/django_python/apps/marketing_leads/carts/apps.py
/home/ubuntu/django_python/apps/marketing_leads/carts/choices.py
/home/ubuntu/django_python/apps/marketing_leads/carts/conf.py
/home/ubuntu/django_python/apps/marketing_leads/carts/constants.py
/home/ubuntu/django_python/apps/marketing_leads/carts/dtos/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/exceptions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/filters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/forms/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/interfaces/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/listeners/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/managers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/middleware/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/migrations/0001_initial.py
/home/ubuntu/django_python/apps/marketing_leads/carts/migrations/0002_initial.py
/home/ubuntu/django_python/apps/marketing_leads/carts/migrations/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/models/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/models/cart_profile.py
/home/ubuntu/django_python/apps/marketing_leads/carts/permissions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/presenters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/selectors/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/marketing_leads/carts/serializers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/serializers/cart_serializer.py
/home/ubuntu/django_python/apps/marketing_leads/carts/services/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/services/cart_service.py
/home/ubuntu/django_python/apps/marketing_leads/carts/services/cart_summary_service.py
/home/ubuntu/django_python/apps/marketing_leads/carts/signals/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/tasks/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/templates/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/templates/carts/my_cart.html
/home/ubuntu/django_python/apps/marketing_leads/carts/tests/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/urls.py
/home/ubuntu/django_python/apps/marketing_leads/carts/utils/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/validators/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/views/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/carts/views/cart_portal_views.py
/home/ubuntu/django_python/apps/marketing_leads/carts/views/cart_views.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/admin.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/apps.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/choices.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/conf.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/constants.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/dtos/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/exceptions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/filters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/forms/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/interfaces/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/listeners/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/managers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/middleware/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/migrations/0001_initial.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/migrations/0002_initial.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/migrations/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/models/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/models/checkout_profile.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/permissions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/presenters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/selectors/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/serializers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/serializers/checkout_serializer.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/services/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/services/checkout_service.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/signals/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/tasks/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/templates/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/templates/checkout_flows/checkout_portal.html
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/tests/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/urls.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/utils/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/validators/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/views/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/views/checkout_portal_views.py
/home/ubuntu/django_python/apps/marketing_leads/checkout_flows/views/checkout_views.py
/home/ubuntu/django_python/apps/marketing_leads/conf.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/admin.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/apps.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/choices.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/conf.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/constants.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/dtos/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/exceptions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/filters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/forms/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/interfaces/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/listeners/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/managers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/middleware/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/migrations/0001_initial.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/migrations/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/models/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/models/coupon_profile.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/permissions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/presenters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/selectors/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/serializers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/serializers/coupon_serializer.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/services/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/services/coupon_service.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/services/portal_services.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/signals/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/tasks/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/templates/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/templates/coupons_discounts/manage_coupons.html
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/tests/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/urls.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/utils/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/validators/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/views/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/views/coupon_portal_views.py
/home/ubuntu/django_python/apps/marketing_leads/coupons_discounts/views/coupon_views.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/admin.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/apps.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/choices.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/conf.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/constants.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/dtos/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/exceptions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/filters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/forms/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/interfaces/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/listeners/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/managers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/middleware/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/migrations/0001_initial.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/migrations/0002_customerleadprofile_catalogue_and_more.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/migrations/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/models/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/models/lead_profile.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/permissions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/presenters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/selectors/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/serializers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/serializers/lead_serializer.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/services/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/services/lead_service.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/services/portal_services.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/signals/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/tasks/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/templates/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/templates/customer_leads/rfq_leads.html
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/tests/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/urls.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/utils/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/validators/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/views/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/views/lead_portal_views.py
/home/ubuntu/django_python/apps/marketing_leads/customer_leads/views/lead_views.py
/home/ubuntu/django_python/apps/marketing_leads/orders/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/admin.py
/home/ubuntu/django_python/apps/marketing_leads/orders/apps.py
/home/ubuntu/django_python/apps/marketing_leads/orders/choices.py
/home/ubuntu/django_python/apps/marketing_leads/orders/conf.py
/home/ubuntu/django_python/apps/marketing_leads/orders/constants.py
/home/ubuntu/django_python/apps/marketing_leads/orders/dtos/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/exceptions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/filters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/forms/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/interfaces/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/listeners/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/managers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/middleware/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/migrations/0001_initial.py
/home/ubuntu/django_python/apps/marketing_leads/orders/migrations/0002_initial.py
/home/ubuntu/django_python/apps/marketing_leads/orders/migrations/0003_orderitem_catalogue_orderitem_variant_label_and_more.py
/home/ubuntu/django_python/apps/marketing_leads/orders/migrations/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/models/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/models/order_profile.py
/home/ubuntu/django_python/apps/marketing_leads/orders/permissions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/presenters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/selectors/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/marketing_leads/orders/serializers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/serializers/order_serializer.py
/home/ubuntu/django_python/apps/marketing_leads/orders/services/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/services/order_service.py
/home/ubuntu/django_python/apps/marketing_leads/orders/signals/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/tasks/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/templates/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/templates/orders/my_orders.html
/home/ubuntu/django_python/apps/marketing_leads/orders/templates/orders/order_detail.html
/home/ubuntu/django_python/apps/marketing_leads/orders/tests/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/urls.py
/home/ubuntu/django_python/apps/marketing_leads/orders/utils/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/validators/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/views/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/orders/views/order_portal_views.py
/home/ubuntu/django_python/apps/marketing_leads/orders/views/order_views.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/admin.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/apps.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/choices.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/conf.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/constants.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/dtos/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/exceptions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/filters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/forms/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/interfaces/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/listeners/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/managers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/middleware/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/migrations/0001_initial.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/migrations/0002_initial.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/migrations/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/models/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/models/notification_profile.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/permissions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/presenters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/selectors/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/serializers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/serializers/notification_serializer.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/services/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/services/notification_service.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/services/portal_services.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/services/whatsapp_service.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/signals/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/tasks/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/templates/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/templates/push_notifications/notifications_inbox.html
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/tests/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/urls.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/utils/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/validators/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/views/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/views/notification_portal_views.py
/home/ubuntu/django_python/apps/marketing_leads/push_notifications/views/notification_views.py
/home/ubuntu/django_python/apps/marketing_leads/urls.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/admin.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/apps.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/choices.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/conf.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/constants.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/dtos/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/dtos/wishlists_dtos.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/exceptions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/filters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/forms/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/interfaces/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/listeners/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/managers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/middleware/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/migrations/0001_initial.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/migrations/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/models/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/models/wishlist_profile.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/permissions/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/presenters/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/selectors/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/selectors/wishlists_selectors.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/serializers/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/serializers/wishlist_serializer.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/services/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/services/wishlists_service.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/signals/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/tasks/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/templates/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/tests/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/urls.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/utils/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/validators/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/views/__init__.py
/home/ubuntu/django_python/apps/marketing_leads/wishlists/views/wishlist_views.py
/home/ubuntu/django_python/apps/professional_network/__init__.py
/home/ubuntu/django_python/apps/professional_network/apps.py
/home/ubuntu/django_python/apps/professional_network/conf.py
/home/ubuntu/django_python/apps/professional_network/enquiries/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/admin.py
/home/ubuntu/django_python/apps/professional_network/enquiries/apps.py
/home/ubuntu/django_python/apps/professional_network/enquiries/choices.py
/home/ubuntu/django_python/apps/professional_network/enquiries/conf.py
/home/ubuntu/django_python/apps/professional_network/enquiries/constants.py
/home/ubuntu/django_python/apps/professional_network/enquiries/dtos/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/exceptions/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/filters/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/forms/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/interfaces/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/listeners/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/managers/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/middleware/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/migrations/0001_initial.py
/home/ubuntu/django_python/apps/professional_network/enquiries/migrations/0002_skillenquiry_booking_date_skillenquiry_booking_slot_and_more.py
/home/ubuntu/django_python/apps/professional_network/enquiries/migrations/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/models/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/models/enquiry.py
/home/ubuntu/django_python/apps/professional_network/enquiries/permissions/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/presenters/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/selectors/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/selectors/enquiry_selectors.py
/home/ubuntu/django_python/apps/professional_network/enquiries/serializers/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/services/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/services/enquiry_services.py
/home/ubuntu/django_python/apps/professional_network/enquiries/signals/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/tasks/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/templates/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/templates/enquiries/inbox.html
/home/ubuntu/django_python/apps/professional_network/enquiries/templates/enquiries/send_modal.html
/home/ubuntu/django_python/apps/professional_network/enquiries/tests/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/urls.py
/home/ubuntu/django_python/apps/professional_network/enquiries/utils/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/validators/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/views/__init__.py
/home/ubuntu/django_python/apps/professional_network/enquiries/views/inbox_views.py
/home/ubuntu/django_python/apps/professional_network/enquiries/views/send_enquiry.py
/home/ubuntu/django_python/apps/professional_network/management/__init__.py
/home/ubuntu/django_python/apps/professional_network/management/admin.py
/home/ubuntu/django_python/apps/professional_network/management/commands/__init__.py
/home/ubuntu/django_python/apps/professional_network/management/commands/import_service_categories.py
/home/ubuntu/django_python/apps/professional_network/migrations/0001_initial.py
/home/ubuntu/django_python/apps/professional_network/migrations/0002_initial.py
/home/ubuntu/django_python/apps/professional_network/migrations/0003_remove_professionalmedia_profile_and_more.py
/home/ubuntu/django_python/apps/professional_network/migrations/__init__.py
/home/ubuntu/django_python/apps/professional_network/models/__init__.py
/home/ubuntu/django_python/apps/professional_network/models/admin.py
/home/ubuntu/django_python/apps/professional_network/models/profiles.py
/home/ubuntu/django_python/apps/professional_network/models/service_request.py
/home/ubuntu/django_python/apps/professional_network/profiles/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/admin.py
/home/ubuntu/django_python/apps/professional_network/profiles/apps.py
/home/ubuntu/django_python/apps/professional_network/profiles/choices.py
/home/ubuntu/django_python/apps/professional_network/profiles/conf.py
/home/ubuntu/django_python/apps/professional_network/profiles/constants.py
/home/ubuntu/django_python/apps/professional_network/profiles/dtos/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/exceptions/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/filters/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/forms/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/interfaces/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/listeners/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/managers/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/middleware/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/migrations/0001_initial.py
/home/ubuntu/django_python/apps/professional_network/profiles/migrations/0002_professionalprofile_approval_status_and_more.py
/home/ubuntu/django_python/apps/professional_network/profiles/migrations/0003_professionalprofile_response_sla_and_more.py
/home/ubuntu/django_python/apps/professional_network/profiles/migrations/0004_alter_professionalprofile_approval_status.py
/home/ubuntu/django_python/apps/professional_network/profiles/migrations/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/models/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/models/availability.py
/home/ubuntu/django_python/apps/professional_network/profiles/models/skill_profile.py
/home/ubuntu/django_python/apps/professional_network/profiles/permissions/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/presenters/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/selectors/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/serializers/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/services/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/services/profile_services.py
/home/ubuntu/django_python/apps/professional_network/profiles/signals/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/tasks/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/templates/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/templates/professional_network/service_directory.html
/home/ubuntu/django_python/apps/professional_network/profiles/templates/professional_network/service_provider_detail.html
/home/ubuntu/django_python/apps/professional_network/profiles/templates/professional_network/service_workspace.html
/home/ubuntu/django_python/apps/professional_network/profiles/templates/profiles/create_skill.html
/home/ubuntu/django_python/apps/professional_network/profiles/templates/profiles/manage_schedule.html
/home/ubuntu/django_python/apps/professional_network/profiles/tests/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/urls.py
/home/ubuntu/django_python/apps/professional_network/profiles/utils/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/validators/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/views/__init__.py
/home/ubuntu/django_python/apps/professional_network/profiles/views/leave_management.py
/home/ubuntu/django_python/apps/professional_network/profiles/views/profile_create.py
/home/ubuntu/django_python/apps/professional_network/ratings/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/admin.py
/home/ubuntu/django_python/apps/professional_network/ratings/apps.py
/home/ubuntu/django_python/apps/professional_network/ratings/choices.py
/home/ubuntu/django_python/apps/professional_network/ratings/conf.py
/home/ubuntu/django_python/apps/professional_network/ratings/constants.py
/home/ubuntu/django_python/apps/professional_network/ratings/dtos/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/exceptions/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/filters/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/forms/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/interfaces/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/listeners/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/managers/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/middleware/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/migrations/0001_initial.py
/home/ubuntu/django_python/apps/professional_network/ratings/migrations/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/models/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/models/review.py
/home/ubuntu/django_python/apps/professional_network/ratings/permissions/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/presenters/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/selectors/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/serializers/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/services/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/services/rating_services.py
/home/ubuntu/django_python/apps/professional_network/ratings/signals/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/tasks/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/templates/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/templates/ratings/review_form.html
/home/ubuntu/django_python/apps/professional_network/ratings/tests/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/urls.py
/home/ubuntu/django_python/apps/professional_network/ratings/utils/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/validators/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/views/__init__.py
/home/ubuntu/django_python/apps/professional_network/ratings/views/rating_views.py
/home/ubuntu/django_python/apps/professional_network/search_engine/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/admin.py
/home/ubuntu/django_python/apps/professional_network/search_engine/apps.py
/home/ubuntu/django_python/apps/professional_network/search_engine/choices.py
/home/ubuntu/django_python/apps/professional_network/search_engine/conf.py
/home/ubuntu/django_python/apps/professional_network/search_engine/constants.py
/home/ubuntu/django_python/apps/professional_network/search_engine/dtos/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/exceptions/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/filters/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/forms/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/interfaces/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/listeners/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/managers/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/middleware/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/migrations/0001_initial.py
/home/ubuntu/django_python/apps/professional_network/search_engine/migrations/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/models/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/models/search_log.py
/home/ubuntu/django_python/apps/professional_network/search_engine/permissions/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/presenters/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/selectors/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/selectors/search_selectors.py
/home/ubuntu/django_python/apps/professional_network/search_engine/serializers/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/services/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/services/search_services.py
/home/ubuntu/django_python/apps/professional_network/search_engine/signals/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/tasks/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/templates/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/templates/search_engine/directory_home.html
/home/ubuntu/django_python/apps/professional_network/search_engine/templates/search_engine/search_results.html
/home/ubuntu/django_python/apps/professional_network/search_engine/tests/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/urls.py
/home/ubuntu/django_python/apps/professional_network/search_engine/utils/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/validators/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/views/__init__.py
/home/ubuntu/django_python/apps/professional_network/search_engine/views/search_views.py
/home/ubuntu/django_python/apps/professional_network/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/professional_network/serializers/__init__.py
/home/ubuntu/django_python/apps/professional_network/serializers/professional_serializer.py
/home/ubuntu/django_python/apps/professional_network/service_categries/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/admin.py
/home/ubuntu/django_python/apps/professional_network/service_categries/apps.py
/home/ubuntu/django_python/apps/professional_network/service_categries/choices.py
/home/ubuntu/django_python/apps/professional_network/service_categries/conf.py
/home/ubuntu/django_python/apps/professional_network/service_categries/constants.py
/home/ubuntu/django_python/apps/professional_network/service_categries/dtos/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/dtos/service_categries_dtos.py
/home/ubuntu/django_python/apps/professional_network/service_categries/exceptions/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/exceptions/service_categries_exceptions.py
/home/ubuntu/django_python/apps/professional_network/service_categries/filters/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/filters/service_categries_filters.py
/home/ubuntu/django_python/apps/professional_network/service_categries/forms/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/forms/service_categries_forms.py
/home/ubuntu/django_python/apps/professional_network/service_categries/interfaces/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/listeners/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/managers/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/managers/service_categries_managers.py
/home/ubuntu/django_python/apps/professional_network/service_categries/middleware/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/migrations/0001_initial.py
/home/ubuntu/django_python/apps/professional_network/service_categries/migrations/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/models/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/models/service_categries_model.py
/home/ubuntu/django_python/apps/professional_network/service_categries/permissions/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/permissions/service_categries_permissions.py
/home/ubuntu/django_python/apps/professional_network/service_categries/presenters/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/selectors/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/selectors/service_category_selectors.py
/home/ubuntu/django_python/apps/professional_network/service_categries/selectors/service_categries_selectors.py
/home/ubuntu/django_python/apps/professional_network/service_categries/serializers/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/serializers/service_categries_serializer.py
/home/ubuntu/django_python/apps/professional_network/service_categries/services/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/services/service_categries_service.py
/home/ubuntu/django_python/apps/professional_network/service_categries/signals/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/signals/service_categries_signals.py
/home/ubuntu/django_python/apps/professional_network/service_categries/tasks/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/tasks/service_categries_tasks.py
/home/ubuntu/django_python/apps/professional_network/service_categries/templates/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/templates/service_categries/service_categries_dashboard.html
/home/ubuntu/django_python/apps/professional_network/service_categries/templates/service_categries/service_categries_manage.html
/home/ubuntu/django_python/apps/professional_network/service_categries/tests/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/tests/test_service_categries.py
/home/ubuntu/django_python/apps/professional_network/service_categries/urls.py
/home/ubuntu/django_python/apps/professional_network/service_categries/utils/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/utils/service_categries_utils.py
/home/ubuntu/django_python/apps/professional_network/service_categries/validators/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/validators/service_categries_validators.py
/home/ubuntu/django_python/apps/professional_network/service_categries/views/__init__.py
/home/ubuntu/django_python/apps/professional_network/service_categries/views/service_categries_views.py
/home/ubuntu/django_python/apps/professional_network/services/portal_services.py
/home/ubuntu/django_python/apps/professional_network/services/service_ai_helper.py
/home/ubuntu/django_python/apps/professional_network/urls.py
/home/ubuntu/django_python/apps/professional_network/views/__init__.py
/home/ubuntu/django_python/apps/professional_network/views/directory_views.py
/home/ubuntu/django_python/apps/professional_network/views/professional_views.py
/home/ubuntu/django_python/apps/professional_network/views/service_portal_views.py
/home/ubuntu/django_python/apps/professional_network/views/workspace_views.py
/home/ubuntu/django_python/apps/systems/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/admin.py
/home/ubuntu/django_python/apps/systems/analytics/apps.py
/home/ubuntu/django_python/apps/systems/analytics/choices.py
/home/ubuntu/django_python/apps/systems/analytics/conf.py
/home/ubuntu/django_python/apps/systems/analytics/constants.py
/home/ubuntu/django_python/apps/systems/analytics/dtos/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/exceptions/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/filters/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/forms/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/interfaces/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/listeners/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/managers/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/middleware/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/migrations/0001_initial.py
/home/ubuntu/django_python/apps/systems/analytics/migrations/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/models/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/models/analytics_profile.py
/home/ubuntu/django_python/apps/systems/analytics/permissions/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/presenters/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/selectors/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/serializers/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/serializers/analytics_serializer.py
/home/ubuntu/django_python/apps/systems/analytics/services/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/services/analytics_service.py
/home/ubuntu/django_python/apps/systems/analytics/services/forecasting_service.py
/home/ubuntu/django_python/apps/systems/analytics/signals/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/tasks/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/templates/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/templates/systems/command_center.html
/home/ubuntu/django_python/apps/systems/analytics/tests/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/urls.py
/home/ubuntu/django_python/apps/systems/analytics/utils/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/validators/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/views/__init__.py
/home/ubuntu/django_python/apps/systems/analytics/views/analytics_views.py
/home/ubuntu/django_python/apps/systems/audits/__init__.py
/home/ubuntu/django_python/apps/systems/audits/admin.py
/home/ubuntu/django_python/apps/systems/audits/apps.py
/home/ubuntu/django_python/apps/systems/audits/choices.py
/home/ubuntu/django_python/apps/systems/audits/conf.py
/home/ubuntu/django_python/apps/systems/audits/constants.py
/home/ubuntu/django_python/apps/systems/audits/dtos/__init__.py
/home/ubuntu/django_python/apps/systems/audits/exceptions/__init__.py
/home/ubuntu/django_python/apps/systems/audits/filters/__init__.py
/home/ubuntu/django_python/apps/systems/audits/forms/__init__.py
/home/ubuntu/django_python/apps/systems/audits/interfaces/__init__.py
/home/ubuntu/django_python/apps/systems/audits/listeners/__init__.py
/home/ubuntu/django_python/apps/systems/audits/managers/__init__.py
/home/ubuntu/django_python/apps/systems/audits/middleware/__init__.py
/home/ubuntu/django_python/apps/systems/audits/migrations/0001_initial.py
/home/ubuntu/django_python/apps/systems/audits/migrations/0002_initial.py
/home/ubuntu/django_python/apps/systems/audits/migrations/__init__.py
/home/ubuntu/django_python/apps/systems/audits/models/__init__.py
/home/ubuntu/django_python/apps/systems/audits/models/audit_profile.py
/home/ubuntu/django_python/apps/systems/audits/permissions/__init__.py
/home/ubuntu/django_python/apps/systems/audits/presenters/__init__.py
/home/ubuntu/django_python/apps/systems/audits/selectors/__init__.py
/home/ubuntu/django_python/apps/systems/audits/serializers/__init__.py
/home/ubuntu/django_python/apps/systems/audits/serializers/audit_serializer.py
/home/ubuntu/django_python/apps/systems/audits/services/__init__.py
/home/ubuntu/django_python/apps/systems/audits/services/audit_service.py
/home/ubuntu/django_python/apps/systems/audits/signals/__init__.py
/home/ubuntu/django_python/apps/systems/audits/tasks/__init__.py
/home/ubuntu/django_python/apps/systems/audits/templates/__init__.py
/home/ubuntu/django_python/apps/systems/audits/tests/__init__.py
/home/ubuntu/django_python/apps/systems/audits/urls.py
/home/ubuntu/django_python/apps/systems/audits/utils/__init__.py
/home/ubuntu/django_python/apps/systems/audits/validators/__init__.py
/home/ubuntu/django_python/apps/systems/audits/views/__init__.py
/home/ubuntu/django_python/apps/systems/audits/views/audit_views.py
/home/ubuntu/django_python/apps/systems/integrations/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/admin.py
/home/ubuntu/django_python/apps/systems/integrations/apps.py
/home/ubuntu/django_python/apps/systems/integrations/choices.py
/home/ubuntu/django_python/apps/systems/integrations/conf.py
/home/ubuntu/django_python/apps/systems/integrations/constants.py
/home/ubuntu/django_python/apps/systems/integrations/dtos/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/exceptions/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/filters/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/forms/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/interfaces/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/listeners/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/managers/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/middleware/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/migrations/0001_initial.py
/home/ubuntu/django_python/apps/systems/integrations/migrations/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/models/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/models/integration_profile.py
/home/ubuntu/django_python/apps/systems/integrations/permissions/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/presenters/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/selectors/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/serializers/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/serializers/integration_serializer.py
/home/ubuntu/django_python/apps/systems/integrations/services/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/services/integration_service.py
/home/ubuntu/django_python/apps/systems/integrations/services/notebooklm_service.py
/home/ubuntu/django_python/apps/systems/integrations/signals/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/tasks/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/templates/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/tests/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/urls.py
/home/ubuntu/django_python/apps/systems/integrations/utils/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/validators/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/views/__init__.py
/home/ubuntu/django_python/apps/systems/integrations/views/integration_views.py
/home/ubuntu/django_python/apps/systems/selectors/small_selectors.py
/home/ubuntu/django_python/apps/systems/selectors/systems_portal_selectors.py
/home/ubuntu/django_python/apps/systems/services/ai_auto_rfq_service.py
/home/ubuntu/django_python/apps/systems/services/ai_concierge_service.py
/home/ubuntu/django_python/apps/systems/services/copilot_service.py
/home/ubuntu/django_python/apps/systems/services/stock_sync_service.py
/home/ubuntu/django_python/apps/systems/services/systems_portal_service.py
/home/ubuntu/django_python/apps/systems/urls.py
/home/ubuntu/django_python/apps/systems/views/ai_api_views.py
/home/ubuntu/django_python/apps/systems/views/command_center_views.py
/home/ubuntu/django_python/apps/systems/views/external_api_views.py
/home/ubuntu/django_python/apps/systems/views/systems_portal_views.py
/home/ubuntu/django_python/apps/users/__init__.py
/home/ubuntu/django_python/apps/users/executives/__init__.py
/home/ubuntu/django_python/apps/users/executives/admin.py
/home/ubuntu/django_python/apps/users/executives/apps.py
/home/ubuntu/django_python/apps/users/executives/choices.py
/home/ubuntu/django_python/apps/users/executives/conf.py
/home/ubuntu/django_python/apps/users/executives/constants.py
/home/ubuntu/django_python/apps/users/executives/context_processors.py
/home/ubuntu/django_python/apps/users/executives/docs/__init__.py
/home/ubuntu/django_python/apps/users/executives/dtos/__init__.py
/home/ubuntu/django_python/apps/users/executives/exceptions/__init__.py
/home/ubuntu/django_python/apps/users/executives/filters/__init__.py
/home/ubuntu/django_python/apps/users/executives/forms/__init__.py
/home/ubuntu/django_python/apps/users/executives/interfaces/__init__.py
/home/ubuntu/django_python/apps/users/executives/listeners/__init__.py
/home/ubuntu/django_python/apps/users/executives/managers/__init__.py
/home/ubuntu/django_python/apps/users/executives/middleware/__init__.py
/home/ubuntu/django_python/apps/users/executives/migrations/0001_initial.py
/home/ubuntu/django_python/apps/users/executives/migrations/0002_initial.py
/home/ubuntu/django_python/apps/users/executives/migrations/0003_executiveprofile_assigned_activities_and_more.py
/home/ubuntu/django_python/apps/users/executives/migrations/__init__.py
/home/ubuntu/django_python/apps/users/executives/models/__init__.py
/home/ubuntu/django_python/apps/users/executives/models/executive_profile.py
/home/ubuntu/django_python/apps/users/executives/permissions/__init__.py
/home/ubuntu/django_python/apps/users/executives/presenters/__init__.py
/home/ubuntu/django_python/apps/users/executives/selectors/__init__.py
/home/ubuntu/django_python/apps/users/executives/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/users/executives/serializers/__init__.py
/home/ubuntu/django_python/apps/users/executives/serializers/executive_serializer.py
/home/ubuntu/django_python/apps/users/executives/services/__init__.py
/home/ubuntu/django_python/apps/users/executives/services/executive_nav_service.py
/home/ubuntu/django_python/apps/users/executives/services/executive_service.py
/home/ubuntu/django_python/apps/users/executives/signals/__init__.py
/home/ubuntu/django_python/apps/users/executives/tasks/__init__.py
/home/ubuntu/django_python/apps/users/executives/templates/__init__.py
/home/ubuntu/django_python/apps/users/executives/templates/executives/commissions.html
/home/ubuntu/django_python/apps/users/executives/templates/executives/dashboard.html
/home/ubuntu/django_python/apps/users/executives/templates/executives/inspections.html
/home/ubuntu/django_python/apps/users/executives/templates/executives/leads.html
/home/ubuntu/django_python/apps/users/executives/templates/executives/navbar.html
/home/ubuntu/django_python/apps/users/executives/templates/executives/onboarding.html
/home/ubuntu/django_python/apps/users/executives/templates/executives/overview.html
/home/ubuntu/django_python/apps/users/executives/templates/executives/profile.html
/home/ubuntu/django_python/apps/users/executives/templates/executives/reports.html
/home/ubuntu/django_python/apps/users/executives/tests/__init__.py
/home/ubuntu/django_python/apps/users/executives/urls.py
/home/ubuntu/django_python/apps/users/executives/utils/__init__.py
/home/ubuntu/django_python/apps/users/executives/validators/__init__.py
/home/ubuntu/django_python/apps/users/executives/views/__init__.py
/home/ubuntu/django_python/apps/users/executives/views/executive_views.py
/home/ubuntu/django_python/apps/users/members/__init__.py
/home/ubuntu/django_python/apps/users/members/admin.py
/home/ubuntu/django_python/apps/users/members/apps.py
/home/ubuntu/django_python/apps/users/members/choices.py
/home/ubuntu/django_python/apps/users/members/conf.py
/home/ubuntu/django_python/apps/users/members/constants.py
/home/ubuntu/django_python/apps/users/members/context_processors.py
/home/ubuntu/django_python/apps/users/members/docs/__init__.py
/home/ubuntu/django_python/apps/users/members/dtos/__init__.py
/home/ubuntu/django_python/apps/users/members/exceptions/__init__.py
/home/ubuntu/django_python/apps/users/members/filters/__init__.py
/home/ubuntu/django_python/apps/users/members/forms/__init__.py
/home/ubuntu/django_python/apps/users/members/forms/role_forms.py
/home/ubuntu/django_python/apps/users/members/interfaces/__init__.py
/home/ubuntu/django_python/apps/users/members/listeners/__init__.py
/home/ubuntu/django_python/apps/users/members/management/__init__.py
/home/ubuntu/django_python/apps/users/members/management/admin.py
/home/ubuntu/django_python/apps/users/members/management/commands/__init__.py
/home/ubuntu/django_python/apps/users/members/management/commands/show_users.py
/home/ubuntu/django_python/apps/users/members/managers/__init__.py
/home/ubuntu/django_python/apps/users/members/middleware/__init__.py
/home/ubuntu/django_python/apps/users/members/migrations/0001_initial.py
/home/ubuntu/django_python/apps/users/members/migrations/0002_initial.py
/home/ubuntu/django_python/apps/users/members/migrations/0003_memberprofile_assigned_seller.py
/home/ubuntu/django_python/apps/users/members/migrations/__init__.py
/home/ubuntu/django_python/apps/users/members/models/__init__.py
/home/ubuntu/django_python/apps/users/members/models/member_profile.py
/home/ubuntu/django_python/apps/users/members/permissions/__init__.py
/home/ubuntu/django_python/apps/users/members/presenters/__init__.py
/home/ubuntu/django_python/apps/users/members/selectors/__init__.py
/home/ubuntu/django_python/apps/users/members/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/users/members/serializers/__init__.py
/home/ubuntu/django_python/apps/users/members/serializers/member_serializer.py
/home/ubuntu/django_python/apps/users/members/services/__init__.py
/home/ubuntu/django_python/apps/users/members/services/member_service.py
/home/ubuntu/django_python/apps/users/members/services/portal_services.py
/home/ubuntu/django_python/apps/users/members/signals/__init__.py
/home/ubuntu/django_python/apps/users/members/tasks/__init__.py
/home/ubuntu/django_python/apps/users/members/templates/__init__.py
/home/ubuntu/django_python/apps/users/members/templates/members/cart.html
/home/ubuntu/django_python/apps/users/members/templates/members/catalogs.html
/home/ubuntu/django_python/apps/users/members/templates/members/dashboard.html
/home/ubuntu/django_python/apps/users/members/templates/members/finances.html
/home/ubuntu/django_python/apps/users/members/templates/members/orders.html
/home/ubuntu/django_python/apps/users/members/templates/members/overview.html
/home/ubuntu/django_python/apps/users/members/templates/members/profile.html
/home/ubuntu/django_python/apps/users/members/templates/members/requests.html
/home/ubuntu/django_python/apps/users/members/templates/members/services.html
/home/ubuntu/django_python/apps/users/members/templates/members/submit_role_request.html
/home/ubuntu/django_python/apps/users/members/templates/members/support.html
/home/ubuntu/django_python/apps/users/members/tests/__init__.py
/home/ubuntu/django_python/apps/users/members/urls.py
/home/ubuntu/django_python/apps/users/members/utils/__init__.py
/home/ubuntu/django_python/apps/users/members/validators/__init__.py
/home/ubuntu/django_python/apps/users/members/views/__init__.py
/home/ubuntu/django_python/apps/users/members/views/member_views.py
/home/ubuntu/django_python/apps/users/merchants/__init__.py
/home/ubuntu/django_python/apps/users/merchants/admin.py
/home/ubuntu/django_python/apps/users/merchants/apps.py
/home/ubuntu/django_python/apps/users/merchants/choices.py
/home/ubuntu/django_python/apps/users/merchants/conf.py
/home/ubuntu/django_python/apps/users/merchants/constants.py
/home/ubuntu/django_python/apps/users/merchants/context_processors.py
/home/ubuntu/django_python/apps/users/merchants/docs/__init__.py
/home/ubuntu/django_python/apps/users/merchants/dtos/__init__.py
/home/ubuntu/django_python/apps/users/merchants/exceptions/__init__.py
/home/ubuntu/django_python/apps/users/merchants/filters/__init__.py
/home/ubuntu/django_python/apps/users/merchants/forms/__init__.py
/home/ubuntu/django_python/apps/users/merchants/interfaces/__init__.py
/home/ubuntu/django_python/apps/users/merchants/listeners/__init__.py
/home/ubuntu/django_python/apps/users/merchants/managers/__init__.py
/home/ubuntu/django_python/apps/users/merchants/middleware/__init__.py
/home/ubuntu/django_python/apps/users/merchants/migrations/0001_initial.py
/home/ubuntu/django_python/apps/users/merchants/migrations/0002_initial.py
/home/ubuntu/django_python/apps/users/merchants/migrations/0003_merchantprofile_assigned_executive_and_more.py
/home/ubuntu/django_python/apps/users/merchants/migrations/__init__.py
/home/ubuntu/django_python/apps/users/merchants/models/__init__.py
/home/ubuntu/django_python/apps/users/merchants/models/merchants_profile.py
/home/ubuntu/django_python/apps/users/merchants/permissions/__init__.py
/home/ubuntu/django_python/apps/users/merchants/presenters/__init__.py
/home/ubuntu/django_python/apps/users/merchants/selectors/__init__.py
/home/ubuntu/django_python/apps/users/merchants/serializers/__init__.py
/home/ubuntu/django_python/apps/users/merchants/serializers/merchants_serializer.py
/home/ubuntu/django_python/apps/users/merchants/services/__init__.py
/home/ubuntu/django_python/apps/users/merchants/services/merchants_service.py
/home/ubuntu/django_python/apps/users/merchants/signals/__init__.py
/home/ubuntu/django_python/apps/users/merchants/tasks/__init__.py
/home/ubuntu/django_python/apps/users/merchants/templates/__init__.py
/home/ubuntu/django_python/apps/users/merchants/templates/merchants/bundles.html
/home/ubuntu/django_python/apps/users/merchants/templates/merchants/catalogs.html
/home/ubuntu/django_python/apps/users/merchants/templates/merchants/dashboard.html
/home/ubuntu/django_python/apps/users/merchants/templates/merchants/finances.html
/home/ubuntu/django_python/apps/users/merchants/templates/merchants/logistics.html
/home/ubuntu/django_python/apps/users/merchants/templates/merchants/navbar.html
/home/ubuntu/django_python/apps/users/merchants/templates/merchants/orders.html
/home/ubuntu/django_python/apps/users/merchants/templates/merchants/overview.html
/home/ubuntu/django_python/apps/users/merchants/templates/merchants/profile.html
/home/ubuntu/django_python/apps/users/merchants/tests/__init__.py
/home/ubuntu/django_python/apps/users/merchants/urls.py
/home/ubuntu/django_python/apps/users/merchants/utils/__init__.py
/home/ubuntu/django_python/apps/users/merchants/validators/__init__.py
/home/ubuntu/django_python/apps/users/merchants/views/__init__.py
/home/ubuntu/django_python/apps/users/merchants/views/merchants_views.py
/home/ubuntu/django_python/apps/users/sellers/__init__.py
/home/ubuntu/django_python/apps/users/sellers/admin.py
/home/ubuntu/django_python/apps/users/sellers/apps.py
/home/ubuntu/django_python/apps/users/sellers/choices.py
/home/ubuntu/django_python/apps/users/sellers/conf.py
/home/ubuntu/django_python/apps/users/sellers/constants.py
/home/ubuntu/django_python/apps/users/sellers/context_processors.py
/home/ubuntu/django_python/apps/users/sellers/docs/__init__.py
/home/ubuntu/django_python/apps/users/sellers/dtos/__init__.py
/home/ubuntu/django_python/apps/users/sellers/exceptions/__init__.py
/home/ubuntu/django_python/apps/users/sellers/filters/__init__.py
/home/ubuntu/django_python/apps/users/sellers/forms/__init__.py
/home/ubuntu/django_python/apps/users/sellers/interfaces/__init__.py
/home/ubuntu/django_python/apps/users/sellers/listeners/__init__.py
/home/ubuntu/django_python/apps/users/sellers/managers/__init__.py
/home/ubuntu/django_python/apps/users/sellers/middleware/__init__.py
/home/ubuntu/django_python/apps/users/sellers/migrations/0001_initial.py
/home/ubuntu/django_python/apps/users/sellers/migrations/0002_initial.py
/home/ubuntu/django_python/apps/users/sellers/migrations/0003_sellerprofile_assigned_executive_and_more.py
/home/ubuntu/django_python/apps/users/sellers/migrations/__init__.py
/home/ubuntu/django_python/apps/users/sellers/models/__init__.py
/home/ubuntu/django_python/apps/users/sellers/models/seller_profile.py
/home/ubuntu/django_python/apps/users/sellers/permissions/__init__.py
/home/ubuntu/django_python/apps/users/sellers/presenters/__init__.py
/home/ubuntu/django_python/apps/users/sellers/selectors/__init__.py
/home/ubuntu/django_python/apps/users/sellers/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/users/sellers/serializers/__init__.py
/home/ubuntu/django_python/apps/users/sellers/serializers/seller_serializer.py
/home/ubuntu/django_python/apps/users/sellers/services/__init__.py
/home/ubuntu/django_python/apps/users/sellers/services/portal_services.py
/home/ubuntu/django_python/apps/users/sellers/services/seller_service.py
/home/ubuntu/django_python/apps/users/sellers/signals/__init__.py
/home/ubuntu/django_python/apps/users/sellers/tasks/__init__.py
/home/ubuntu/django_python/apps/users/sellers/templates/__init__.py
/home/ubuntu/django_python/apps/users/sellers/templates/sellers/dashboard.html
/home/ubuntu/django_python/apps/users/sellers/templates/sellers/inventory.html
/home/ubuntu/django_python/apps/users/sellers/templates/sellers/navbar.html
/home/ubuntu/django_python/apps/users/sellers/templates/sellers/orders.html
/home/ubuntu/django_python/apps/users/sellers/templates/sellers/overview.html
/home/ubuntu/django_python/apps/users/sellers/templates/sellers/payouts.html
/home/ubuntu/django_python/apps/users/sellers/templates/sellers/products.html
/home/ubuntu/django_python/apps/users/sellers/templates/sellers/profile.html
/home/ubuntu/django_python/apps/users/sellers/templates/sellers/support.html
/home/ubuntu/django_python/apps/users/sellers/tests/__init__.py
/home/ubuntu/django_python/apps/users/sellers/urls.py
/home/ubuntu/django_python/apps/users/sellers/utils/__init__.py
/home/ubuntu/django_python/apps/users/sellers/validators/__init__.py
/home/ubuntu/django_python/apps/users/sellers/views/__init__.py
/home/ubuntu/django_python/apps/users/sellers/views/seller_views.py
/home/ubuntu/django_python/apps/users/superusers/__init__.py
/home/ubuntu/django_python/apps/users/superusers/admin.py
/home/ubuntu/django_python/apps/users/superusers/apps.py
/home/ubuntu/django_python/apps/users/superusers/choices.py
/home/ubuntu/django_python/apps/users/superusers/conf.py
/home/ubuntu/django_python/apps/users/superusers/constants.py
/home/ubuntu/django_python/apps/users/superusers/context_processors.py
/home/ubuntu/django_python/apps/users/superusers/docs/__init__.py
/home/ubuntu/django_python/apps/users/superusers/dtos/__init__.py
/home/ubuntu/django_python/apps/users/superusers/exceptions/__init__.py
/home/ubuntu/django_python/apps/users/superusers/filters/__init__.py
/home/ubuntu/django_python/apps/users/superusers/forms/__init__.py
/home/ubuntu/django_python/apps/users/superusers/forms/common_profile_forms.py
/home/ubuntu/django_python/apps/users/superusers/forms/core_users_forms.py
/home/ubuntu/django_python/apps/users/superusers/forms/role_forms.py
/home/ubuntu/django_python/apps/users/superusers/interfaces/__init__.py
/home/ubuntu/django_python/apps/users/superusers/listeners/__init__.py
/home/ubuntu/django_python/apps/users/superusers/managers/__init__.py
/home/ubuntu/django_python/apps/users/superusers/middleware/__init__.py
/home/ubuntu/django_python/apps/users/superusers/migrations/0001_initial.py
/home/ubuntu/django_python/apps/users/superusers/migrations/0002_rename_rolerequest_roleupgraderequest_and_more.py
/home/ubuntu/django_python/apps/users/superusers/migrations/0003_coreuser_must_change_password_coreuser_referral_code_and_more.py
/home/ubuntu/django_python/apps/users/superusers/migrations/0004_roleupgraderequest_department_and_more.py
/home/ubuntu/django_python/apps/users/superusers/migrations/0005_alter_roleupgraderequest_status_rolerequestmessage.py
/home/ubuntu/django_python/apps/users/superusers/migrations/__init__.py
/home/ubuntu/django_python/apps/users/superusers/models/__init__.py
/home/ubuntu/django_python/apps/users/superusers/models/address.py
/home/ubuntu/django_python/apps/users/superusers/models/business_profile.py
/home/ubuntu/django_python/apps/users/superusers/models/core_user.py
/home/ubuntu/django_python/apps/users/superusers/models/individual_profile.py
/home/ubuntu/django_python/apps/users/superusers/models/internal_mail.py
/home/ubuntu/django_python/apps/users/superusers/models/role_upgrade_request.py
/home/ubuntu/django_python/apps/users/superusers/models/superuser_models.py
/home/ubuntu/django_python/apps/users/superusers/permissions.py
/home/ubuntu/django_python/apps/users/superusers/permissions/__init__.py
/home/ubuntu/django_python/apps/users/superusers/presenters/__init__.py
/home/ubuntu/django_python/apps/users/superusers/selectors/__init__.py
/home/ubuntu/django_python/apps/users/superusers/selectors/navigation_selectors.py
/home/ubuntu/django_python/apps/users/superusers/selectors/portal_selectors.py
/home/ubuntu/django_python/apps/users/superusers/serializers/__init__.py
/home/ubuntu/django_python/apps/users/superusers/serializers/role_request_serializer.py
/home/ubuntu/django_python/apps/users/superusers/serializers/superuser_serializers.py
/home/ubuntu/django_python/apps/users/superusers/services/__init__.py
/home/ubuntu/django_python/apps/users/superusers/services/governance_hub_service.py
/home/ubuntu/django_python/apps/users/superusers/services/internal_mail_service.py
/home/ubuntu/django_python/apps/users/superusers/services/menu_registry.py
/home/ubuntu/django_python/apps/users/superusers/services/navigation_service.py
/home/ubuntu/django_python/apps/users/superusers/services/network_tree_builder.py
/home/ubuntu/django_python/apps/users/superusers/services/network_tree_service.py
/home/ubuntu/django_python/apps/users/superusers/services/portal_services.py
/home/ubuntu/django_python/apps/users/superusers/services/role_request_service.py
/home/ubuntu/django_python/apps/users/superusers/signals/__init__.py
/home/ubuntu/django_python/apps/users/superusers/tasks/__init__.py
/home/ubuntu/django_python/apps/users/superusers/templates/__init__.py
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/common_profile.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/compose_mail.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/dashboard.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/guest_home.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/guest_services.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/in_account_register.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/login.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/logout.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/manage_assignments.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/manage_role_requests.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/network_tree.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/partials/tree_node.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/register.html
/home/ubuntu/django_python/apps/users/superusers/templates/superusers/update_requirement.html
/home/ubuntu/django_python/apps/users/superusers/tests/__init__.py
/home/ubuntu/django_python/apps/users/superusers/urls.py
/home/ubuntu/django_python/apps/users/superusers/utils/__init__.py
/home/ubuntu/django_python/apps/users/superusers/validators/__init__.py
/home/ubuntu/django_python/apps/users/superusers/views/__init__.py
/home/ubuntu/django_python/apps/users/superusers/views/assignment_views.py
/home/ubuntu/django_python/apps/users/superusers/views/auth_views.py
/home/ubuntu/django_python/apps/users/superusers/views/common_profile_views.py
/home/ubuntu/django_python/apps/users/superusers/views/internal_mail_views.py
/home/ubuntu/django_python/apps/users/superusers/views/network_views.py
/home/ubuntu/django_python/apps/users/superusers/views/role_request_admin_views.py
/home/ubuntu/django_python/apps/users/superusers/views/role_request_api_views.py
/home/ubuntu/django_python/apps/users/superusers/views/role_request_submit_views.py
/home/ubuntu/django_python/apps/users/superusers/views/role_request_views.py
/home/ubuntu/django_python/apps/users/superusers/views/superuser_views.py
/home/ubuntu/django_python/apps/users/urls.py
/home/ubuntu/django_python/cli.py
/home/ubuntu/django_python/cli/audit_routes.py
/home/ubuntu/django_python/cli/clean.py
/home/ubuntu/django_python/cli/common.py
/home/ubuntu/django_python/cli/db.py
/home/ubuntu/django_python/cli/dep.py
/home/ubuntu/django_python/cli/fix_val.py
/home/ubuntu/django_python/cli/git_hub.py
/home/ubuntu/django_python/cli/inspect.py
/home/ubuntu/django_python/cli/opener.py
/home/ubuntu/django_python/cli/run.py
/home/ubuntu/django_python/cli/smart_dump.py
/home/ubuntu/django_python/cli/sync_admin.py
/home/ubuntu/django_python/cli/sync_all.py
/home/ubuntu/django_python/cli/sync_apps.py
/home/ubuntu/django_python/cli/sync_conf.py
/home/ubuntu/django_python/cli/sync_init.py
/home/ubuntu/django_python/cli/sync_menus.py
/home/ubuntu/django_python/cli/sync_tests.py
/home/ubuntu/django_python/cli/sync_urls.py
/home/ubuntu/django_python/cli/test.py
/home/ubuntu/django_python/core/__init__.py
/home/ubuntu/django_python/core/asgi.py
/home/ubuntu/django_python/core/contantcs.py
/home/ubuntu/django_python/core/urls.py
/home/ubuntu/django_python/core/wsgi.py
/home/ubuntu/django_python/db.sqlite3
/home/ubuntu/django_python/deploy_live.sh
/home/ubuntu/django_python/deploy_ubuntu.sh
/home/ubuntu/django_python/generate_app_conf.py
/home/ubuntu/django_python/ku)
/home/ubuntu/django_python/logs/sync_urls_audit.json
/home/ubuntu/django_python/manage.py
/home/ubuntu/django_python/media/catalogues/3d/bottle.glb
/home/ubuntu/django_python/media/catalogues/3d/camera.glb
/home/ubuntu/django_python/media/catalogues/3d/chair.glb
/home/ubuntu/django_python/media/catalogues/3d/glasses.glb
/home/ubuntu/django_python/media/catalogues/3d/helmet.glb
/home/ubuntu/django_python/media/catalogues/3d/lantern.glb
/home/ubuntu/django_python/media/catalogues/photos/mrc-chair-002_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-chair-002_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-chair-002_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-chair-002_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-elec-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-elec-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-elec-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-elec-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-laser-003_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-laser-003_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-laser-003_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-laser-003_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-mach-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-mach-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-mach-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-mach-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-pack-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-pack-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-pack-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-pack-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-ship-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-ship-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-ship-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-ship-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-solr-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-solr-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-solr-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-solr-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-text-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-text-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-text-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-text-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-tool-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-tool-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-tool-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/mrc-tool-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-appl-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-appl-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-appl-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-appl-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-bag-003_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-bag-003_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-bag-003_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-bag-003_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-cam-006_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-cam-006_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-cam-006_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-cam-006_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-elec-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-elec-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-elec-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-elec-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-fash-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-fash-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-fash-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-fash-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-food-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-food-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-food-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-food-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-home-001_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-home-001_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-home-001_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-home-001_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-lamp-004_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-lamp-004_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-lamp-004_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-lamp-004_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-saffron-005_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-saffron-005_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-saffron-005_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-saffron-005_deg90.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-silk-007_deg0.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-silk-007_deg180.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-silk-007_deg270.jpg
/home/ubuntu/django_python/media/catalogues/photos/slr-silk-007_deg90.jpg
/home/ubuntu/django_python/media/professionals/events/django-cloud-engineer-event.png
/home/ubuntu/django_python/media/professionals/events/electrical-inverter-specialist-event.png
/home/ubuntu/django_python/media/professionals/media/django-cloud-engineer-sample.png
/home/ubuntu/django_python/media/professionals/media/electrical-inverter-specialist-sample.png
/home/ubuntu/django_python/media/professionals/stories/django-cloud-engineer-story.png
/home/ubuntu/django_python/media/professionals/stories/electrical-inverter-specialist-story.png
/home/ubuntu/django_python/media/services/galleries/svc_1.jpg
/home/ubuntu/django_python/media/services/galleries/svc_10.jpg
/home/ubuntu/django_python/media/services/galleries/svc_11.jpg
/home/ubuntu/django_python/media/services/galleries/svc_12.jpg
/home/ubuntu/django_python/media/services/galleries/svc_13.jpg
/home/ubuntu/django_python/media/services/galleries/svc_14.jpg
/home/ubuntu/django_python/media/services/galleries/svc_17.jpg
/home/ubuntu/django_python/media/services/galleries/svc_18.jpg
/home/ubuntu/django_python/media/services/galleries/svc_19.jpg
/home/ubuntu/django_python/media/services/galleries/svc_2.jpg
/home/ubuntu/django_python/media/services/galleries/svc_3.jpg
/home/ubuntu/django_python/media/services/galleries/svc_4.jpg
/home/ubuntu/django_python/media/services/galleries/svc_5.jpg
/home/ubuntu/django_python/media/services/galleries/svc_6.jpg
/home/ubuntu/django_python/media/services/galleries/svc_7.jpg
/home/ubuntu/django_python/media/services/galleries/svc_8.jpg
/home/ubuntu/django_python/media/services/galleries/svc_9.jpg
/home/ubuntu/django_python/plash(q)
/home/ubuntu/django_python/preview.sh
/home/ubuntu/django_python/rename_merchant_to_merchants.py
/home/ubuntu/django_python/requirements.txt
/home/ubuntu/django_python/settings/__init__.py
/home/ubuntu/django_python/settings/base.py
/home/ubuntu/django_python/settings/local.py
/home/ubuntu/django_python/settings/production.py
/home/ubuntu/django_python/settings/testing.py
/home/ubuntu/django_python/t.urlopen(urllib.request.Request(u, headers=hdr), timeout=20).read()
/home/ubuntu/django_python/templates/base.html
/home/ubuntu/django_python/templates/base1.html
/home/ubuntu/django_python/templates/common/auth_portal.html
/home/ubuntu/django_python/templates/partials/ai_concierge_widget.html
/home/ubuntu/django_python/templates/partials/approval_thread_box.html
/home/ubuntu/django_python/vc_queries = {

=== 3. URL ENDPOINTS EXTRACTED ===
 • core -> ['', 'admin/', 'api/v1/common/', 'api/v1/catalogs/', 'api/v1/customer_supports/', 'api/v1/finances/', 'api/v1/logistics/', 'api/v1/marketing_leads/', 'api/v1/professional_network/', 'api/v1/systems/', 'api/v1/users/']
 • apps/common -> ['auth/', 'login/', 'register/', 'logout/', 'coverage-scopes/']
 • apps/customer_supports -> ['faqs/', 'helpdesk_tickets/', 'live_chats/', 'return_refunds/', 'portal/']
 • apps/customer_supports/faqs -> ['faq-list/', 'faq-create/']
 • apps/customer_supports/live_chats -> ['chat-room/', 'room/']
 • apps/customer_supports/helpdesk_tickets -> ['ticket-list/', 'ticket-create/']
 • apps/customer_supports/return_refunds -> ['refund-list/', 'refund-request/']
 • apps/finances -> ['bank_accounts/', 'payment_gateways/', 'payouts/', 'taxes/', 'portal/escrow/', 'portal/bank-accounts/', 'portal/payouts/', 'portal/wallet/', 'portal/gst-invoices/', 'portal/gst-invoices/<int:pk>/print/']
 • apps/finances/payment_gateways -> ['payment-gateway/']
 • apps/finances/payouts -> ['payout/']
 • apps/finances/taxes -> ['tax/']
 • apps/finances/bank_accounts -> ['bank-account/']
 • apps/marketing_leads -> ['carts/', 'checkout_flows/', 'coupons_discounts/', 'customer_leads/', 'orders/', 'push_notifications/', 'wishlists/']
 • apps/marketing_leads/orders -> ['my-orders/', 'my-orders/<int:pk>/', '']
 • apps/marketing_leads/coupons_discounts -> ['coupon-discount/', 'portal/']
 • apps/marketing_leads/wishlists -> ['wishlist/']
 • apps/marketing_leads/customer_leads -> ['customer-lead/', 'portal/']
 • apps/marketing_leads/carts -> ['my-cart/', '']
 • apps/marketing_leads/checkout_flows -> ['portal/', 'razorpay/create-order/', 'razorpay/verify/', '']
 • apps/marketing_leads/push_notifications -> ['push-notification/', 'portal/']
 • apps/systems -> ['analytics/', 'audits/', 'integrations/', 'portal/', 'portal/ai-concierge/', 'portal/ai-auto-rfq/', 'portal/ai-price-advisor/', 'portal/external-feed/', 'portal/external-enquiry/', 'portal/external-stock-sync/', 'pwa/manifest.json', 'pwa/sw.js']
 • apps/systems/analytics -> ['profile/']
 • apps/systems/audits -> ['audit-log/']
 • apps/systems/integrations -> ['integration-profile/']
 • apps/catalogs -> ['attributes/', 'bundles_kits/', 'catalog_medias/', 'catalog_statuses/', 'catalog_wishlist/', 'categories/', 'core_catalogs/', 'inventories/', 'pricing_extras/', 'pricing_tiers/', 'reviews_ratings/', 'search_filters/', 'specifications/', 'variants/']
 • apps/catalogs/reviews_ratings -> ['review-rating-list-create-a-p-i/']
 • apps/catalogs/categories -> ['category-list-create-a-p-i/']
 • apps/catalogs/search_filters -> ['search-filter-list-create-a-p-i/']
 • apps/catalogs/specifications -> ['specification-list-create-a-p-i/']
 • apps/catalogs/pricing_tiers -> ['pricing-tier-list-create-a-p-i/']
 • apps/catalogs/bundles_kits -> ['bundle-kit-list-create-a-p-i/']
 • apps/catalogs/catalog_wishlist -> ['list-create-a-p-i/']
 • apps/catalogs/attributes -> ['attribute-list-create-a-p-i/']
 • apps/catalogs/pricing_extras -> ['pricing-extra-list-create-a-p-i/']
 • apps/catalogs/variants -> ['variant-list-create-a-p-i/']
 • apps/catalogs/catalog_medias -> ['catalog-media-list-create-a-p-i/']
 • apps/catalogs/core_catalogs -> ['api/marketplace-autocomplete/', 'core-catalog-list-create-a-p-i/', 'workspace/', 'manage-details/<int:pk>/', 'categories/', 'categories-search/', 'bundles/', 'wishlist/', 'configure-pricing/<int:pk>/', 'ai-analyze/', 'external-import/', 'sync/<int:pk>/', 'approve/<int:pk>/', 'marketplace/', 'marketplace/<int:pk>/', 'wishlist/toggle/<int:pk>/', 'review/submit/<int:pk>/', 'cart/add/<int:pk>/']
 • apps/catalogs/inventories -> ['inventory-list-create-a-p-i/']
 • apps/catalogs/catalog_statuses -> ['catalog-status-list-create-a-p-i/']
 • apps/users -> ['members/', 'superusers/', 'executives/', 'merchants/', 'sellers/']
 • apps/users/superusers -> ['guest-home/', 'guest-services/', 'in-account-register/', 'role-dashboard-redirect/', 'dashboard/', 'common-profile/', 'network-tree/', 'role-request/', 'role-request/submit/', 'manage-roles/', 'manage-roles/<int:pk>/', 'manage-assignments/', '', 'overview/', 'products/', 'inventory/', 'orders/', 'payouts/', 'support/', 'profile/']
 • apps/users/sellers -> ['', 'overview/', 'products/', 'inventory/', 'orders/', 'payouts/', 'support/', 'profile/']
 • apps/users/executives -> ['dashboard/', 'dashboard/', 'executive-dashboard/', 'leads/', 'inspections/', 'onboarding/', 'commissions/', 'reports/', 'profile/']
 • apps/users/merchants -> ['', 'overview/', 'catalogs/', 'bundles/', 'orders/', 'logistics/', 'finances/', 'profile/']
 • apps/users/members -> ['dashboard/', 'catalogs/', 'catalogs/add-to-cart/<int:product_id>/', 'catalogs/toggle-wishlist/<int:product_id>/', 'orders/', 'profile/', 'requests/', 'services/']
 • apps/logistics -> ['shipments/', 'warehouse_transfers/', 'portal/', 'portal/transfers/', 'portal/returns/']
 • apps/logistics/warehouse_transfers -> ['approve-transfer/', 'warehouse-transfer/', 'field-inspection-upload/']
 • apps/logistics/shipments -> ['create-shipment/', 'live-shipment-tracking-a-p-i/', 'track-shipment/']
 • apps/professional_network -> ['enquiries/', 'profiles/', 'ratings/', 'search_engine/', 'service_categries/', 'portal/', 'portal/provider/<int:pk>/', 'portal/workspace/', 'professional-profile/', 'service-request/']
 • apps/professional_network/search_engine -> ['directory-home/', 'professional-search/']
 • apps/professional_network/profiles -> ['update-availability/', 'create-profile/']
 • apps/professional_network/ratings -> ['create-rating/']
 • apps/professional_network/enquiries -> ['inbox/', 'send-enquiry/']
 • apps/professional_network/service_categries -> ['service-category/', 'service-attribute/', 'service-listing/', 'service-variation-plan/']

=== 4. DJANGO MODELS SUMMARY ===
 • apps/common -> Models: ['ApprovalThreadMessage']
 • apps/customer_supports/faqs/models -> Models: ['FAQProfile']
 • apps/customer_supports/live_chats/models -> Models: ['LiveChatMessage']
 • apps/customer_supports/helpdesk_tickets/models -> Models: ['HelpdeskTicket']
 • apps/customer_supports/return_refunds/models -> Models: ['ReturnRefundProfile']
 • apps/finances/payment_gateways/models -> Models: ['PaymentGatewayConfig', 'EscrowTransaction']
 • apps/finances/payouts/models -> Models: ['PayoutProfile', 'LoyaltyWallet', 'WalletTransaction']
 • apps/finances/taxes/models -> Models: ['TaxProfile', 'InHouseGSTInvoice']
 • apps/finances/commissions/models -> Models: ['CommissionProfile']
 • apps/finances/bank_accounts/models -> Models: ['BankAccountProfile']
 • apps/marketing_leads/orders/models -> Models: ['OrderProfile', 'OrderItem']
 • apps/marketing_leads/ads_campaigns/models -> Models: ['AdsCampaignProfile']
 • apps/marketing_leads/coupons_discounts/models -> Models: ['CouponDiscountProfile']
 • apps/marketing_leads/wishlists/models -> Models: ['Wishlist']
 • apps/marketing_leads/customer_leads/models -> Models: ['CustomerLeadProfile']
 • apps/marketing_leads/carts/models -> Models: ['CartProfile', 'CartItem']
 • apps/marketing_leads/checkout_flows/models -> Models: ['CheckoutProfile']
 • apps/marketing_leads/push_notifications/models -> Models: ['PushNotificationProfile']
 • apps/systems/analytics/models -> Models: ['AnalyticsProfile']
 • apps/systems/audits/models -> Models: ['AuditLogProfile']
 • apps/systems/integrations/models -> Models: ['IntegrationProfile']
 • apps/catalogs/reviews_ratings/models -> Models: ['ReviewRatingProfile']
 • apps/catalogs/categories/models -> Models: ['CategoryProfile']
 • apps/catalogs/search_filters/models -> Models: ['SearchFilterProfile']
 • apps/catalogs/specifications/models -> Models: ['SpecificationProfile']
 • apps/catalogs/pricing_tiers/models -> Models: ['PricingTierProfile']
 • apps/catalogs/bundles_kits/models -> Models: ['BundleKitProfile']
 • apps/catalogs/catalog_wishlist/models -> Models: ['CatalogWishlistProfile']
 • apps/catalogs/attributes/models -> Models: ['AttributeProfile']
 • apps/catalogs/pricing_extras/models -> Models: ['PricingExtraProfile']
 • apps/catalogs/variants/models -> Models: ['CatalogVariantProfile']
 • apps/catalogs/catalog_medias/models -> Models: ['CatalogMediaProfile']
 • apps/catalogs/core_catalogs/models -> Models: ['CoreCatalogProfile']
 • apps/catalogs/inventories/models -> Models: ['InventoryProfile']
 • apps/catalogs/catalog_statuses/models -> Models: ['CatalogStatusProfile']
 • apps/users/superusers/models -> Models: ['UserAddress', 'BusinessProfile', 'IndividualProfile', 'InternalMail', 'RoleUpgradeRequest', 'RoleRequestMessage', 'SuperuserProfile']
 • apps/users/sellers/models -> Models: ['SellerProfile']
 • apps/users/executives/models -> Models: ['ExecutiveProfile']
 • apps/users/merchants/models -> Models: ['MerchantProfile']
 • apps/users/members/models -> Models: ['MemberProfile']
 • apps/logistics/returns/models -> Models: ['LogisticsReturnProfile']
 • apps/logistics/logistics_partners/models -> Models: ['LogisticsPartnerProfile']
 • apps/logistics/warehouse_transfers/models -> Models: ['WarehouseTransferProfile']
 • apps/logistics/shipments/models -> Models: ['ShipmentProfile']
 • apps/professional_network/search_engine/models -> Models: ['SearchLog']
 • apps/professional_network/profiles/models -> Models: ['ProviderAvailability', 'ProfessionalProfile', 'ProfessionalMedia', 'ProfessionalStory', 'ProfessionalEvent']
 • apps/professional_network/models -> Models: ['ProfessionalProfile', 'ServiceRequest']
 • apps/professional_network/ratings/models -> Models: ['SkillRating']
 • apps/professional_network/enquiries/models -> Models: ['SkillEnquiry']
 • apps/professional_network/service_categries/models -> Models: ['ServiceCategory', 'ServiceAttribute', 'ServiceListing', 'ServiceVariationPlan']

=== 5. WORKFLOW & CROSS-APP DEPENDENCIES ===
 • apps/common -> Depends on Apps: ['users', 'common']
 • apps/common/management/commands -> Depends on Apps: ['catalogs', 'professional_network', 'logistics', 'finances', 'marketing_leads']
 • apps/common/services -> Depends on Apps: ['common']
 • apps/customer_supports -> Depends on Apps: ['customer_supports']
 • apps/customer_supports/faqs/forms -> Depends on Apps: ['customer_supports']
 • apps/customer_supports/faqs/views -> Depends on Apps: ['customer_supports']
 • apps/customer_supports/live_chats/forms -> Depends on Apps: ['customer_supports']
 • apps/customer_supports/helpdesk_tickets/forms -> Depends on Apps: ['customer_supports']
 • apps/customer_supports/helpdesk_tickets/views -> Depends on Apps: ['customer_supports']
 • apps/customer_supports/selectors -> Depends on Apps: ['users', 'customer_supports', 'marketing_leads']
 • apps/customer_supports/services -> Depends on Apps: ['customer_supports', 'logistics', 'marketing_leads']
 • apps/customer_supports/return_refunds/forms -> Depends on Apps: ['customer_supports']
 • apps/customer_supports/return_refunds/views -> Depends on Apps: ['customer_supports']
 • apps/customer_supports/views -> Depends on Apps: ['users', 'customer_supports', 'marketing_leads']
 • apps/finances -> Depends on Apps: ['finances']
 • apps/finances/payment_gateways/services -> Depends on Apps: ['finances', 'marketing_leads']
 • apps/finances/payment_gateways/views -> Depends on Apps: ['finances']
 • apps/finances/payouts/views -> Depends on Apps: ['finances']
 • apps/finances/taxes/services -> Depends on Apps: ['users', 'finances']
 • apps/finances/taxes/views -> Depends on Apps: ['finances']
 • apps/finances/selectors -> Depends on Apps: ['finances', 'marketing_leads']
 • apps/finances/commissions/services -> Depends on Apps: ['finances', 'catalogs']
 • apps/finances/services -> Depends on Apps: ['finances', 'marketing_leads']
 • apps/finances/bank_accounts/serializers -> Depends on Apps: ['finances']
 • apps/finances/bank_accounts/views -> Depends on Apps: ['finances']
 • apps/finances/views -> Depends on Apps: ['finances']
 • apps/marketing_leads/orders/selectors -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/orders/serializers -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/orders/views -> Depends on Apps: ['users', 'finances', 'marketing_leads', 'logistics']
 • apps/marketing_leads/coupons_discounts/selectors -> Depends on Apps: ['users', 'marketing_leads']
 • apps/marketing_leads/coupons_discounts/services -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/coupons_discounts/views -> Depends on Apps: ['users', 'marketing_leads']
 • apps/marketing_leads/wishlists/selectors -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/wishlists/serializers -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/wishlists/views -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/customer_leads/selectors -> Depends on Apps: ['users', 'marketing_leads', 'catalogs']
 • apps/marketing_leads/customer_leads/services -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/customer_leads/views -> Depends on Apps: ['users', 'marketing_leads', 'catalogs']
 • apps/marketing_leads/carts/selectors -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/carts/services -> Depends on Apps: ['finances', 'marketing_leads', 'systems', 'catalogs']
 • apps/marketing_leads/carts/serializers -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/carts/views -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/checkout_flows/selectors -> Depends on Apps: ['users', 'marketing_leads']
 • apps/marketing_leads/checkout_flows/views -> Depends on Apps: ['finances', 'marketing_leads']
 • apps/marketing_leads/push_notifications/selectors -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/push_notifications/services -> Depends on Apps: ['marketing_leads']
 • apps/marketing_leads/push_notifications/views -> Depends on Apps: ['users', 'marketing_leads']
 • apps/systems -> Depends on Apps: ['systems']
 • apps/systems/analytics/services -> Depends on Apps: ['marketing_leads', 'catalogs']
 • apps/systems/analytics/views -> Depends on Apps: ['systems']
 • apps/systems/selectors -> Depends on Apps: ['users', 'catalogs', 'professional_network', 'systems', 'finances', 'marketing_leads']
 • apps/systems/services -> Depends on Apps: ['catalogs', 'professional_network', 'systems', 'common', 'marketing_leads']
 • apps/systems/audits/views -> Depends on Apps: ['systems']
 • apps/systems/integrations/views -> Depends on Apps: ['systems']
 • apps/systems/views -> Depends on Apps: ['users', 'systems']
 • apps/catalogs/reviews_ratings/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/reviews_ratings/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/reviews_ratings/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/reviews_ratings/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/reviews_ratings/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/categories/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/categories/management/commands -> Depends on Apps: ['catalogs']
 • apps/catalogs/categories/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/categories/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/categories/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/categories/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/search_filters/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/search_filters/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/search_filters/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/search_filters/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/search_filters/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/specifications/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/specifications/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/specifications/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/specifications/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/specifications/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_tiers/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_tiers/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_tiers/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_tiers/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_tiers/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/bundles_kits/validators -> Depends on Apps: ['catalogs']
 • apps/catalogs/bundles_kits/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/bundles_kits/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/bundles_kits/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/bundles_kits/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/bundles_kits/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_wishlist/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_wishlist/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_wishlist/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_wishlist/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_wishlist/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/attributes/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/attributes/management/commands -> Depends on Apps: ['catalogs']
 • apps/catalogs/attributes/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/attributes/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/attributes/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/attributes/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_extras/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_extras/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_extras/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_extras/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/pricing_extras/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/variants/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/variants/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/variants/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/variants/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/variants/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_medias/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_medias/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_medias/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_medias/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_medias/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/core_catalogs/validators -> Depends on Apps: ['catalogs']
 • apps/catalogs/core_catalogs/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/core_catalogs/management/commands -> Depends on Apps: ['catalogs']
 • apps/catalogs/core_catalogs/selectors -> Depends on Apps: ['users', 'marketing_leads', 'catalogs']
 • apps/catalogs/core_catalogs/services -> Depends on Apps: ['users', 'catalogs']
 • apps/catalogs/core_catalogs/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/core_catalogs/views -> Depends on Apps: ['users', 'common', 'professional_network', 'catalogs']
 • apps/catalogs/inventories/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/inventories/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/inventories/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/inventories/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/inventories/views -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_statuses/forms -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_statuses/selectors -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_statuses/services -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_statuses/serializers -> Depends on Apps: ['catalogs']
 • apps/catalogs/catalog_statuses/views -> Depends on Apps: ['catalogs']
 • apps/users/superusers -> Depends on Apps: ['users']
 • apps/users/superusers/forms -> Depends on Apps: ['users']
 • apps/users/superusers/permissions -> Depends on Apps: ['users']
 • apps/users/superusers/selectors -> Depends on Apps: ['users', 'professional_network', 'catalogs']
 • apps/users/superusers/services -> Depends on Apps: ['users']
 • apps/users/superusers/serializers -> Depends on Apps: ['users']
 • apps/users/superusers/views -> Depends on Apps: ['users', 'professional_network', 'catalogs']
 • apps/users/sellers -> Depends on Apps: ['users']
 • apps/users/sellers/selectors -> Depends on Apps: ['catalogs']
 • apps/users/sellers/services -> Depends on Apps: ['users', 'catalogs']
 • apps/users/sellers/serializers -> Depends on Apps: ['users']
 • apps/users/sellers/views -> Depends on Apps: ['users', 'catalogs']
 • apps/users/executives -> Depends on Apps: ['users']
 • apps/users/executives/selectors -> Depends on Apps: ['users']
 • apps/users/executives/services -> Depends on Apps: ['users']
 • apps/users/executives/serializers -> Depends on Apps: ['users']
 • apps/users/executives/views -> Depends on Apps: ['users']
 • apps/users/merchants -> Depends on Apps: ['users']
 • apps/users/merchants/services -> Depends on Apps: ['users']
 • apps/users/merchants/serializers -> Depends on Apps: ['users']
 • apps/users/members -> Depends on Apps: ['users']
 • apps/users/members/forms -> Depends on Apps: ['users']
 • apps/users/members/selectors -> Depends on Apps: ['users', 'catalogs']
 • apps/users/members/services -> Depends on Apps: ['users', 'marketing_leads', 'catalogs']
 • apps/users/members/serializers -> Depends on Apps: ['users']
 • apps/users/members/views -> Depends on Apps: ['users', 'marketing_leads', 'catalogs']
 • apps/logistics -> Depends on Apps: ['logistics']
 • apps/logistics/selectors -> Depends on Apps: ['users', 'marketing_leads', 'logistics']
 • apps/logistics/services -> Depends on Apps: ['finances', 'marketing_leads', 'logistics']
 • apps/logistics/warehouse_transfers -> Depends on Apps: ['logistics']
 • apps/logistics/views -> Depends on Apps: ['users', 'logistics']
 • apps/logistics/shipments -> Depends on Apps: ['logistics']
 • apps/professional_network/search_engine/selectors -> Depends on Apps: ['professional_network']
 • apps/professional_network/search_engine/services -> Depends on Apps: ['professional_network']
 • apps/professional_network/search_engine/views -> Depends on Apps: ['professional_network']
 • apps/professional_network/profiles/services -> Depends on Apps: ['professional_network']
 • apps/professional_network/profiles/views -> Depends on Apps: ['professional_network']
 • apps/professional_network/models -> Depends on Apps: ['professional_network']
 • apps/professional_network/ratings/models -> Depends on Apps: ['professional_network']
 • apps/professional_network/ratings/services -> Depends on Apps: ['professional_network']
 • apps/professional_network/ratings/views -> Depends on Apps: ['professional_network']
 • apps/professional_network/management/commands -> Depends on Apps: ['professional_network']
 • apps/professional_network/selectors -> Depends on Apps: ['users', 'professional_network']
 • apps/professional_network/enquiries/models -> Depends on Apps: ['professional_network']
 • apps/professional_network/enquiries/selectors -> Depends on Apps: ['professional_network']
 • apps/professional_network/enquiries/services -> Depends on Apps: ['professional_network']
 • apps/professional_network/enquiries/views -> Depends on Apps: ['professional_network']
 • apps/professional_network/services -> Depends on Apps: ['finances', 'professional_network', 'marketing_leads', 'common']
 • apps/professional_network/serializers -> Depends on Apps: ['professional_network']
 • apps/professional_network/service_categries/selectors -> Depends on Apps: ['professional_network']
 • apps/professional_network/service_categries/serializers -> Depends on Apps: ['professional_network']
 • apps/professional_network/service_categries/views -> Depends on Apps: ['professional_network']
 • apps/professional_network/views -> Depends on Apps: ['users', 'common', 'professional_network']
 • cli -> Depends on Apps: ['users']

=== 6. FLOW CHART / ARCHITECTURE DIAGRAM (Mermaid) ===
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

=== 7. GIT INTEGRATION STATUS ===
 • Modified Files  : ['README.md', 'apps/catalogs/core_catalogs/services/marketplace_tier_service.py', 'apps/catalogs/core_catalogs/templates/catalogs/catalogue_marketplace.html', 'apps/catalogs/core_catalogs/urls.py', 'apps/catalogs/core_catalogs/views/marketplace_portal_views.py', 'apps/professional_network/selectors/portal_selectors.py', 'core/urls.py', 'documents/AI_PROJECT_CONTEXT.md', 'settings/base.py']
 • Untracked Files : []