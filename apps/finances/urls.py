from django.urls import include, path

from apps.finances.views.accounting_views import accounting_portal_view
from apps.finances.views.erp_zoho_core_views import (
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

urlpatterns = [
    path('bank_accounts/', include('apps.finances.bank_accounts.urls')),
    path('payment_gateways/', include('apps.finances.payment_gateways.urls')),
    path('payouts/', include('apps.finances.payouts.urls')),
    path('taxes/', include('apps.finances.taxes.urls')),
    path('portal/escrow/', escrow_dashboard_view, name='escrow_dashboard'),
    path('portal/bank-accounts/', bank_accounts_portal_view, name='bank_portal'),
    path('portal/payouts/', payouts_portal_view, name='payout_portal'),
    path('portal/wallet/', loyalty_wallet_view, name='loyalty_wallet'),
    path('portal/gst-invoices/', gst_invoices_view, name='gst_invoices'),
    path('portal/gst-invoices/<int:pk>/print/', gst_invoice_print_view, name='gst_invoice_print'),
    path("portal/accounting/", accounting_portal_view, name="accounting_portal"),
    path("portal/erp/", erp_workspace_view, name="erp_workspace"),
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
    path("erp/purchase-docs/", erp_purchase_docs_api, name="erp_purchase_docs_api"),
    path("erp/payments/", erp_payments_api, name="erp_payments_api"),
    path("erp/locks/", erp_locks_api, name="erp_locks_api"),
    path("erp/reports/", erp_reports_api, name="erp_reports_api"),
]