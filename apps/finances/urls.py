from .views.sales_portal_views import sales_workspace_view, sales_form_view, sales_status_action_view, sales_bulk_convert_view
from .views.parties_portal_views import parties_portal_view, party_form_view
from apps.finances.views.payout_wallet_views import executive_incentives_api
from django.urls import include, path

from apps.finances.views.accounting_views import accounting_portal_view
from apps.finances.views.erp_zoho_core_views import (
    erp_challan_print_view,
    erp_challans_api,
    erp_locks_api,
    erp_parties_api,
    erp_payments_api,
    erp_purchase_docs_api,
    erp_reports_api,
    erp_sales_doc_print_view,
    erp_sales_docs_api,
)
from apps.finances.views.erp_workspace_views import (
    erp_bank_rec_api,
    erp_bom_api,
    erp_gst_summary_api,
    erp_items_api,
    erp_khata_api,
    erp_members_api,
    erp_pos_bills_api,
    erp_pos_receipt_print_view,
    erp_profile_api,
    erp_purchases_api,
    erp_recurring_api,
    erp_workspace_view,
)
from apps.finances.views.finance_portal_views import (
    bank_accounts_portal_view,
    escrow_dashboard_view,
    gst_invoice_print_view,
    gst_invoices_view,
    loyalty_wallet_view,
    payouts_portal_view,
)

app_name = 'finances'

from apps.finances.views import document_sender_views
from apps.finances.views.erp_doc_status_views import erp_doc_status_api

urlpatterns = [
    path('bank_accounts/', include('apps.finances.bank_accounts.urls')),
    path('payment_gateways/', include('apps.finances.payment_gateways.urls')),
    path('payouts/', include('apps.finances.payouts.urls')),
    path('taxes/', include('apps.finances.taxes.urls')),
    path('portal/escrow/', escrow_dashboard_view, name='escrow_dashboard'),
    path('portal/bank-accounts/', bank_accounts_portal_view, name='bank_portal'),
    path('portal/parties/', parties_portal_view, name='parties_portal'),
    path('portal/parties/new/', party_form_view, name='parties_new'),
    path('portal/parties/<int:pk>/edit/', party_form_view, name='parties_edit'),
    path('portal/sales/', sales_workspace_view, name='sales_workspace'),
    path('portal/sales/new/', sales_form_view, name='sales_new'),
    path('portal/sales/<int:pk>/edit/', sales_form_view, name='sales_edit'),
    path('portal/sales/<int:pk>/action/', sales_status_action_view, name='sales_action'),
    path('portal/sales/bulk-convert/', sales_bulk_convert_view, name='sales_bulk_convert'),
    path('portal/payouts/', payouts_portal_view, name='payout_portal'),
    path('portal/executive-incentives/', executive_incentives_api, name='executive_incentives_api'),
    path('portal/wallet/', loyalty_wallet_view, name='loyalty_wallet'),
    path('portal/gst-invoices/', gst_invoices_view, name='gst_invoices'),
    path('portal/gst-invoices/<int:pk>/print/', gst_invoice_print_view, name='gst_invoice_print'),
    path("portal/accounting/", accounting_portal_view, name="accounting_portal"),
    path("portal/erp/", erp_workspace_view, name="erp_workspace"),
    path("erp/docs/send/", document_sender_views.erp_send_document_api, name="erp_send_document_api"),
    path("portal/sender-settings/", document_sender_views.sender_settings_portal, name="sender_settings_portal"),
    path("erp/docs/share-logs/", document_sender_views.erp_document_share_logs_api, name="erp_document_share_logs_api"),
    path("erp/docs/status/", erp_doc_status_api, name="erp_doc_status_api"),
    path("d/<str:token>/", document_sender_views.public_document_share_view, name="public_document_share"),

    path("erp/profile/", erp_profile_api, name="erp_profile_api"),
    path("erp/items/", erp_items_api, name="erp_items_api"),
    path("erp/bom/", erp_bom_api, name="erp_bom_api"),
    path("erp/pos/bills/", erp_pos_bills_api, name="erp_pos_bills_api"),
    path("erp/pos/<int:pk>/print/", erp_pos_receipt_print_view, name="erp_pos_receipt_print"),
    path("erp/members/", erp_members_api, name="erp_members_api"),
    path("erp/khata/", erp_khata_api, name="erp_khata_api"),
    path("erp/purchases/", erp_purchases_api, name="erp_purchases_api"),
    path("erp/bank-rec/", erp_bank_rec_api, name="erp_bank_rec_api"),
    path("erp/recurring/", erp_recurring_api, name="erp_recurring_api"),
    path("erp/gst/summary/", erp_gst_summary_api, name="erp_gst_summary_api"),
    path("erp/parties/", erp_parties_api, name="erp_parties_api"),
    path("erp/sales-docs/", erp_sales_docs_api, name="erp_sales_docs_api"),
    path("erp/sales-docs/<int:pk>/print/", erp_sales_doc_print_view, name="erp_sales_doc_print"),
    path("erp/challans/", erp_challans_api, name="erp_challans_api"),
    path("erp/challans/<int:pk>/print/", erp_challan_print_view, name="erp_challan_print"),
    path("erp/purchase-docs/", erp_purchase_docs_api, name="erp_purchase_docs_api"),
    path("erp/payments/", erp_payments_api, name="erp_payments_api"),
    path("erp/locks/", erp_locks_api, name="erp_locks_api"),
    path("erp/reports/", erp_reports_api, name="erp_reports_api"),
]

from apps.finances.views import erp_zoho_extra_views
urlpatterns += [
    path("erp/price-lists/", erp_zoho_extra_views.erp_price_lists_api, name="erp_price_lists_api"),
    path("erp/inventory-adjustments/", erp_zoho_extra_views.erp_inventory_adjustments_api, name="erp_inventory_adjustments_api"),
    path("erp/accountant/", erp_zoho_extra_views.erp_accountant_api, name="erp_accountant_api"),
    path("erp/projects/", erp_zoho_extra_views.erp_projects_timesheets_api, name="erp_projects_timesheets_api"),
    path("erp/documents/", erp_zoho_extra_views.erp_documents_vault_api, name="erp_documents_vault_api"),
    path("erp/workflows/", erp_zoho_extra_views.erp_workflows_api, name="erp_workflows_api"),
]

urlpatterns += [
    path("erp/marketplace-sync/", erp_zoho_extra_views.erp_marketplace_sync_api, name="erp_marketplace_sync_api"),
]


from apps.finances.views import erp_world_no1_views
urlpatterns += [
    path("erp/ai-bookkeeping/", erp_world_no1_views.erp_ai_voice_bookkeeping_api, name="erp_ai_voice_bookkeeping_api"),
    path("erp/itc-radar-trust/", erp_world_no1_views.erp_itc_radar_trust_api, name="erp_itc_radar_trust_api"),
]

urlpatterns += [
    path("erp/ai-cfo/", erp_world_no1_views.erp_autonomous_cfo_api, name="erp_autonomous_cfo_api"),
]
