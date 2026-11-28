from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path, include
from erp import views as v
from erp import order_views as ov
from erp import team_views as tmv
from erp import channel_views as chv
from erp import dealer_request_views as drv
from erp import secondary_views as scs
from erp import api_views as apv
from accounts import api_auth as apa
from erp import insight_views as iv
from erp import pdf_views as pdfv
from erp import maintenance_views as mtv
from erp import bin_views as bnv
from erp import support_views as spv
from erp import collect_views as cv
from erp import return_views as rtv
from erp import budget_views as bdv
from erp import commission_views as cmv
from erp import deposit_views as dpv
from erp import tds_views as tdv
from accounts.auth_views import SignInView
from django.views.generic import RedirectView
from django.db import connection
from django.http import HttpResponse
from django.views.decorators.cache import never_cache


@never_cache
def healthz(request):
    """Load-balancer / Docker health check: the app answers and the database is reachable."""
    with connection.cursor() as c:
        c.execute('SELECT 1')
    return HttpResponse('ok', content_type='text/plain')


urlpatterns = [
    path('healthz/', healthz, name='healthz'),
    # Mobile API v1 (Android apps)
    path('api/v1/auth/login/', apa.login, name='api_login'),
    path('api/v1/auth/verify/', apa.verify, name='api_verify'),
    path('api/v1/auth/logout/', apa.logout, name='api_logout'),
    path('api/v1/auth/web-session/', apa.web_session, name='api_web_session'),
    path('api/v1/auth/bridge/<str:key>/', apa.bridge, name='api_bridge'),
    path('api/v1/me/', apv.me, name='api_me'),
    path('api/v1/modules/', apv.modules, name='api_modules'),
    path('api/v1/work/', apv.work, name='api_work'),
    path('api/v1/dealer/summary/', apv.dealer_summary, name='api_dealer_summary'),
    path('api/v1/dealer/invoices/', apv.dealer_invoices, name='api_dealer_invoices'),
    path('api/v1/dealer/ledger/', apv.dealer_ledger, name='api_dealer_ledger'),
    path('api/v1/dealer/products/', apv.dealer_products, name='api_dealer_products'),
    path('api/v1/dealer/orders/', apv.dealer_orders, name='api_dealer_orders'),
    path('api/v1/dealer/orders/<int:pk>/cancel/', apv.dealer_order_cancel, name='api_dealer_order_cancel'),
    path('api/v1/dealer/secondary/', apv.dealer_secondary, name='api_dealer_secondary'),
    path('api/v1/driver/summary/', apv.driver_summary, name='api_driver_summary'),
    path('api/v1/driver/trips/', apv.driver_trips, name='api_driver_trips'),
    path('api/v1/driver/trips/<int:pk>/', apv.driver_trip, name='api_driver_trip'),
    path('api/v1/driver/trips/<int:pk>/deliver/', apv.driver_deliver, name='api_driver_deliver'),
    path('api/v1/driver/trips/<int:pk>/incident/', apv.driver_incident, name='api_driver_incident'),
    path('api/v1/sales/summary/', apv.sales_summary, name='api_sales_summary'),
    path('api/v1/sales/customers/', apv.sales_customers, name='api_sales_customers'),
    path('api/v1/sales/orders/', apv.sales_orders, name='api_sales_orders'),
    path('api/v1/sales/dealer-requests/', apv.sales_dealer_requests, name='api_sales_dealer_requests'),
    # Keep privileged sign-in on the same throttled, styled authentication flow.
    path('admin/login/', SignInView.as_view(), name='admin_signin'),
    path('admin/password_change/', RedirectView.as_view(pattern_name='password_change')),
    path('admin/password_change/done/', RedirectView.as_view(pattern_name='password_change_done')),
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('', iv.launcher, name='dashboard'),
    path('m/<slug:key>/', iv.module_home, name='module_home'),
    path('dashboards/overview/', iv.home, name='overview'),
    path('dashboards/drill/<slug:kind>/', iv.drill, name='insight_drill'),
    path('dashboards/definitions/', iv.definitions, name='insight_definitions'),
    path('dashboards/report-packs/', iv.report_packs, name='report_packs'),
    path('dashboards/<slug:area>/', iv.dashboard_area, name='insight_area'),
    path('my-work/', iv.my_work, name='my_work'),
    path('pdf/report/<slug:kind>/', pdfv.report_pdf, name='report_pdf'),
    path('pdf/<slug:kind>/<int:pk>/', pdfv.document_pdf, name='document_pdf'),
    path('support/', spv.tickets, name='tickets'),
    path('support/new/', spv.ticket_new, name='ticket_new'),
    path('support/<int:pk>/', spv.ticket_detail, name='ticket_detail'),
    path('support/<int:pk>/<slug:action>/', spv.ticket_action, name='ticket_action'),
    path('sales/', ov.order_list, {'kind': 'Sale'}, name='sales'),
    path('sales/team/', tmv.sales_team, name='sales_team'),
    path('sales/team/<int:pk>/', tmv.sales_person, name='sales_person'),
    path('channel-commission/', chv.channel_commission, name='channel_commission'),
    path('channel-commission/rate/<int:pk>/<slug:action>/', chv.channel_rate_action, name='channel_rate_action'),
    path('channel-commission/calculate/', chv.channel_calculate, name='channel_calculate'),
    path('channel-commission/run/<int:pk>/', chv.channel_run, name='channel_run'),
    path('purchases/', ov.order_list, {'kind': 'Purchase'}, name='purchases'),
    path('orders/new/<str:kind>/', ov.order_new, name='order_new'),
    path('orders/price/', ov.price_lookup, name='order_price'),
    path('orders/<int:pk>/', ov.order_detail, name='order_detail'),
    path('orders/<int:pk>/edit/', ov.order_edit, name='order_edit'),
    path('orders/<int:pk>/<str:action>/', v.order_action, name='order_action'),
    path('inventory/opening/', v.opening, name='opening'),
    path('quality/new/', v.quality_new, name='quality_new'),
    path('reports/', v.reports, name='reports'),
    path('audit/', v.audit_list, name='audit'),
    path('organisation/', v.organization, name='organization'),
    path('organisation/edit/', v.organization_edit, name='organization_edit'),
    path('organisation/documents/', v.organization_documents, name='organization_documents'),
    path('organisation/documents/new/', v.organization_document_form, name='organization_document_new'),
    path('organisation/documents/<int:pk>/', v.organization_document, name='organization_document'),
    path('organisation/documents/<int:pk>/edit/', v.organization_document_form, name='organization_document_edit'),
    path('organisation/documents/<int:pk>/file/', v.organization_document_file, name='organization_document_file'),
    path('organisation/documents/<int:pk>/delete/', v.organization_document_delete, name='organization_document_delete'),
    path('brand/<str:kind>/', v.brand_asset, name='brand_asset'),
]
from erp import product_views as pv
urlpatterns += [
    path('products/', pv.products, name='products'),
    path('products/new/', pv.product_form, name='products_new'),
    path('products/catalogue/', pv.products_catalogue, name='products_catalogue'),
    path('products/<int:pk>/', pv.product_detail, name='product_detail'),
    path('products/<int:pk>/edit/', pv.product_form, name='products_edit'),
    path('products/<int:pk>/duplicate/', pv.product_duplicate, name='product_duplicate'),
    path('products/<int:pk>/status/', pv.product_status, name='product_status'),
    path('products/<int:pk>/delete/', pv.product_delete, name='product_delete'),
]
from erp import site_views as sv
urlpatterns += [
    path('sites/', sv.sites, name='sites'),
    path('sites/new/', sv.site_form, name='sites_new'),
    path('sites/<int:pk>/', sv.site_detail, name='site_detail'),
    path('sites/<int:pk>/edit/', sv.site_form, name='sites_edit'),
    path('sites/<int:pk>/status/', sv.site_status, name='site_status'),
    path('sites/<int:pk>/delete/', sv.site_delete, name='site_delete'),
]
from erp import partner_views as ptv
from erp import dealer_views as dlv
urlpatterns += [
    path('partners/', ptv.partners, name='partners'),
    path('partners/new/', ptv.partner_form, name='partners_new'),
    path('partners/<int:pk>/', ptv.partner_detail, name='partner_detail'),
    path('partners/<int:pk>/edit/', ptv.partner_form, name='partners_edit'),
    path('partners/<int:pk>/status/', ptv.partner_status, name='partner_status'),
    path('partners/<int:pk>/upline/', ptv.partner_upline, name='partner_upline'),
    path('partners/<int:pk>/delete/', ptv.partner_delete, name='partner_delete'),
    path('partners/<int:pk>/documents/new/', ptv.partner_document_new, name='partner_document_new'),
    path('partners/<int:pk>/documents/<int:doc_pk>/file/', ptv.partner_document_file, name='partner_document_file'),
    path('partners/<int:pk>/documents/<int:doc_pk>/delete/', ptv.partner_document_delete, name='partner_document_delete'),
]
from erp import influencer_views as iv
urlpatterns += [
    path('influencers/', iv.influencers, name='influencers'),
    path('influencers/districts/', iv.influencer_districts, name='influencer_districts'),
    path('influencers/dealers/', iv.influencer_dealers, name='influencer_dealers'),
    path('influencers/new/', iv.influencer_form, name='influencers_new'),
    path('influencers/import/', iv.influencer_import, name='influencer_import'),
    path('influencers/<int:pk>/', iv.influencer_detail, name='influencer_detail'),
    path('influencers/<int:pk>/edit/', iv.influencer_form, name='influencers_edit'),
    path('influencers/<int:pk>/status/', iv.influencer_status, name='influencer_status'),
    path('influencers/<int:pk>/delete/', iv.influencer_delete, name='influencer_delete'),
    path('influencers/<int:pk>/activities/new/', iv.activity_new, name='influencer_activity_new'),
    path('influencers/<int:pk>/activities/<int:activity_pk>/status/', iv.activity_status, name='influencer_activity_status'),
    path('influencers/<int:pk>/activities/<int:activity_pk>/delete/', iv.activity_delete, name='influencer_activity_delete'),
]
from erp import pricing_views as prv
urlpatterns += [
    path('prices/', prv.prices, name='prices'),
    path('prices/new/', prv.price_form, name='prices_new'),
    path('prices/<int:pk>/edit/', prv.price_form, name='prices_edit'),
    path('prices/<int:pk>/revise/', prv.price_revise, name='price_revise'),
    path('prices/<int:pk>/end/', prv.price_end, name='price_end'),
]
from erp import invoice_views as inv
urlpatterns += [
    path('invoices/', inv.invoices, name='invoices'),
    path('invoices/<int:pk>/', inv.invoice_detail, name='invoice_detail'),
    path('invoices/new/<int:pk>/', inv.invoice_new, name='invoice_new'),
]
from erp import finance_views as fv
urlpatterns += [
    path('receipts/', fv.receipts, name='receipts'),
    path('receipts/new/', fv.receipt_new, name='receipt_new'),
    path('receipts/<int:pk>/', fv.receipt_detail, name='receipt_detail'),
    path('receipts/<int:pk>/bounce/', fv.receipt_bounce, name='receipt_bounce'),
    path('credit-notes/', fv.credit_notes, name='credit_notes'),
    path('credit-notes/<int:pk>/', fv.credit_note_detail, name='credit_note_detail'),
    path('invoices/<int:pk>/credit-note/', fv.credit_note_new, name='credit_note_new'),
    path('outstanding/', fv.outstanding, name='outstanding'),
    path('collections/', cv.collections, name='collections'),
    path('deposits/', dpv.deposits, name='deposits'),
    path('tds/', tdv.tds, name='tds'),
    path('tds/return/', tdv.tds_return, name='tds_return'),
    path('tds/<slug:action>/', tdv.tds_action, name='tds_action'),
    path('deposits/<int:pk>/<slug:action>/', dpv.deposit_decide, name='deposit_decide'),
    path('commission/', cmv.plans, name='commission_plans'),
    path('commission/new/', cmv.plan_form, name='commission_plan_new'),
    path('commission/mine/', cmv.my_commission, name='my_commission'),
    path('commission/<int:pk>/', cmv.plan_detail, name='commission_plan'),
    path('commission/<int:pk>/edit/', cmv.plan_form, name='commission_plan_edit'),
    path('commission/<int:pk>/<slug:action>/', cmv.plan_action, name='commission_plan_action'),
    path('commission/runs/<int:pk>/', cmv.run_detail, name='commission_run'),
    path('commission/runs/<int:pk>/<slug:action>/', cmv.run_action, name='commission_run_action'),
    path('returns/', rtv.returns_list, name='returns'),
    path('returns/new/', rtv.return_new, name='return_new'),
    path('returns/<int:pk>/', rtv.return_detail, name='return_detail'),
    path('returns/<int:pk>/<slug:action>/', rtv.return_action, name='return_action'),
    path('collections/dispute/<int:pk>/resolve/', cv.dispute_resolve, name='dispute_resolve'),
    path('people/', ptv.people, name='people'),
    path('dealer/', dlv.dashboard, name='dealer_dashboard'),
    path('dealer/invoices/', dlv.invoices, name='dealer_invoices'),
    path('dealer/orders/', dlv.order_requests, name='dealer_orders'),
    path('dealer/orders/<int:pk>/cancel/', dlv.order_request_cancel, name='dealer_order_cancel'),
    path('dealer/secondary/', scs.dealer_secondary, name='dealer_secondary'),
    path('sales/secondary/', scs.secondary_sales, name='secondary_sales'),
    path('sales/dealer-requests/', drv.dealer_requests, name='dealer_requests'),
    path('sales/dealer-requests/<int:pk>/', drv.dealer_request, name='dealer_request'),
    path('my-ledger/', fv.my_ledger, name='my_ledger'),
    path('partners/<int:pk>/ledger/', fv.partner_ledger, name='partner_ledger'),
]
from erp import logistics_views as lv
urlpatterns += [
    path('vehicles/', lv.vehicles, name='vehicles'),
    path('vehicles/new/', lv.vehicle_form, name='vehicle_new'),
    path('vehicles/<int:pk>/edit/', lv.vehicle_form, name='vehicle_edit'),
    path('drivers/new/', lv.driver_form, name='driver_new'),
    path('drivers/<int:pk>/edit/', lv.driver_form, name='driver_edit'),
    path('dispatch/', lv.dispatch_board, name='dispatch_board'),
    path('dispatch/plan/<int:order_pk>/', lv.dispatch_new, name='dispatch_new'),
    path('dispatch/<int:pk>/pod-correction/<str:action>/', lv.pod_correction_action, name='pod_correction_action'),
    path('dispatch/<int:pk>/', lv.dispatch_detail, name='dispatch_detail'),
    path('dispatch/<int:pk>/do/<str:action>/', lv.dispatch_action, name='dispatch_action'),
    path('dispatch/<int:pk>/print/<str:doc>/', lv.dispatch_print, name='dispatch_print'),
    path('dispatch/<int:pk>/pod/', lv.dispatch_pod, name='dispatch_pod'),
]
from erp import freight_views as frv
urlpatterns += [
    path('freight/rates/', frv.freight_rates, name='freight_rates'),
    path('freight/rates/new/', frv.freight_rate_form, name='freight_rate_new'),
    path('freight/rates/<int:pk>/edit/', frv.freight_rate_form, name='freight_rate_edit'),
    path('freight/bills/', frv.freight_bills, name='freight_bills'),
    path('freight/bills/new/<int:transporter_pk>/', frv.freight_bill_new, name='freight_bill_new'),
    path('freight/bills/<int:pk>/', frv.freight_bill_detail, name='freight_bill_detail'),
    path('freight/bills/<int:pk>/recovery/<str:action>/',frv.recovery_action,name='freight_recovery_action'),
    path('freight/bills/<int:pk>/<str:decision>/', frv.freight_bill_decide, name='freight_bill_decide'),
]
from erp import procurement_views as pcv
urlpatterns += [
    path('purchase/requests/', pcv.purchase_requests, name='purchase_requests'),
    path('purchase/requests/new/', pcv.pr_form, name='pr_new'),
    path('purchase/requests/reorder/', pcv.reorder, name='reorder'),
    path('purchase/supply-plan/', pcv.supply_plan, name='supply_plan'),
    path('inventory/bins/', bnv.bins, name='bins'),
    path('inventory/bins/<slug:action>/', bnv.bin_action, name='bin_action'),
    path('maintenance/', mtv.maintenance, name='maintenance'),
    path('maintenance/<slug:action>/', mtv.maintenance_action, name='maintenance_action'),
    path('purchase/requests/<int:pk>/', pcv.pr_detail, name='pr_detail'),
    path('purchase/requests/<int:pk>/edit/', pcv.pr_form, name='pr_edit'),
    path('purchase/requests/<int:pk>/direct-po/', pcv.pr_direct, name='pr_direct'),
    path('purchase/requests/<int:pk>/rfq/', pcv.rfq_new, name='rfq_new'),
    path('purchase/requests/<int:pk>/do/<str:action>/', pcv.pr_action, name='pr_action'),
    path('purchase/rfq/', pcv.rfqs, name='rfqs'),
    path('purchase/rfq/<int:pk>/', pcv.rfq_detail, name='rfq_detail'),
    path('purchase/rfq/<int:pk>/quote/<int:supplier_pk>/', pcv.quote_form, name='quote_form'),
    path('purchase/rfq/<int:pk>/award/', pcv.rfq_award, name='rfq_award'),
    path('purchase/rfq/<int:pk>/cancel/', pcv.rfq_cancel, name='rfq_cancel'),
]
from erp import inbound_views as ibv
urlpatterns += [
    path('purchase/receipts/', ibv.inbound, name='inbound'),
    path('purchase/receipts/gate-in/<int:order_pk>/', ibv.grn_new, name='grn_new'),
    path('purchase/receipts/<int:pk>/', ibv.grn_detail, name='grn_detail'),
    path('purchase/receipts/<int:pk>/print/', ibv.grn_print, name='grn_print'),
    path('purchase/receipts/<int:pk>/photo/', ibv.grn_photo, name='grn_photo'),
    path('purchase/receipts/<int:pk>/do/<str:action>/', ibv.grn_action, name='grn_action'),
]
from erp import payables_views as apv
urlpatterns += [
    path('payables/invoices/', apv.supplier_invoices, name='supplier_invoices'),
    path('payables/invoices/new/<int:supplier_pk>/', apv.sinv_new, name='sinv_new'),
    path('payables/invoices/<int:pk>/', apv.sinv_detail, name='sinv_detail'),
    path('payables/invoices/<int:pk>/decide/<str:decision>/', apv.sinv_decide, name='sinv_decide'),
    path('payables/debit-notes/', apv.debit_notes, name='debit_notes'),
    path('payables/debit-notes/new/<int:grn_pk>/', apv.dn_new, name='dn_new'),
    path('payables/debit-notes/<int:pk>/', apv.dn_detail, name='dn_detail'),
]
from erp import stock_views as stv
urlpatterns += [
    path('inventory/', stv.inventory, name='inventory'),
    path('inventory/card/<int:site_pk>/<int:product_pk>/', stv.stock_card, name='stock_card'),
    path('inventory/transfers/', stv.transfers, name='transfers'),
    path('inventory/transfers/new/', stv.transfer_new, name='transfer_new'),
    path('inventory/transfers/<int:pk>/', stv.transfer_detail, name='transfer_detail'),
    path('inventory/transfers/<int:pk>/do/<str:action>/', stv.transfer_action, name='transfer_action'),
    path('inventory/damage/', stv.damages, name='damages'),
    path('inventory/damage/new/', stv.damage_new, name='damage_new'),
    path('inventory/damage/<int:pk>/', stv.damage_detail, name='damage_detail'),
    path('inventory/damage/<int:pk>/decide/', stv.damage_decide, name='damage_decide'),
    path('inventory/damage/<int:pk>/photo/', stv.damage_photo, name='damage_photo'),
    path('inventory/counts/', stv.counts, name='counts'),
    path('inventory/counts/<int:pk>/', stv.count_detail, name='count_detail'),
    path('inventory/counts/<int:pk>/do/<str:action>/', stv.count_action, name='count_action'),
    path('inventory/analysis/', stv.stock_analysis, name='stock_analysis'),
]
from erp import production_views as pdv
urlpatterns += [
    path('production/', pdv.production, name='production'),
    path('production/new/', pdv.production_new, name='production_new'),
    path('production/<int:pk>/', pdv.production_detail, name='production_detail'),
    path('production/<int:pk>/coa/', pdv.coa, name='coa'),
    path('quality/sampling/', pdv.sampling_save, name='sampling_save'),
    path('production/<int:pk>/trace/', pdv.trace, name='trace'),
    path('production/<int:pk>/<str:action>/', pdv.production_action, name='production_action'),
    path('production/recipes/', pdv.recipes, name='recipes'),
    path('production/recipes/new/', pdv.recipe_new, name='recipe_new'),
    path('production/recipes/<int:pk>/approve/', pdv.recipe_approve, name='recipe_approve'),
    path('production/shifts/', pdv.shift_logs, name='shift_logs'),
    path('production/packing/', pdv.packing, name='packing'),
    path('quality/', pdv.quality, name='quality'),
    path('quality/equipment/', pdv.equipment_save, name='equipment_save'),
]
from erp import accounts_views as acv
urlpatterns += [
    path('accounts-ledger/', acv.journals, name='journals'),
    path('accounts-ledger/voucher/new/', acv.voucher_new, name='voucher_new'),
    path('accounts-ledger/cost-centres/', bdv.cost_centres, name='cost_centres'),
    path('accounts-ledger/budgets/', bdv.budgets, name='budgets'),
    path('accounts-ledger/budgets/<int:pk>/', bdv.budget_detail, name='budget_detail'),
    path('accounts-ledger/budgets/<int:pk>/<slug:action>/', bdv.budget_action, name='budget_action'),
    path('accounts-ledger/budget-vs-actual/', bdv.budget_vs_actual, name='budget_vs_actual'),
    path('accounts-ledger/journal/<int:pk>/', acv.journal_detail, name='journal_detail'),
    path('accounts-ledger/journal/<int:pk>/<str:action>/', acv.journal_action, name='journal_action'),
    path('accounts-ledger/trial-balance/', acv.trial_balance, name='trial_balance'),
    path('accounts-ledger/profit-loss/', acv.profit_loss, name='profit_loss'),
    path('accounts-ledger/balance-sheet/', acv.balance_sheet, name='balance_sheet'),
    path('accounts-ledger/account/<int:pk>/', acv.account_ledger, name='account_ledger'),
    path('accounts-ledger/chart/', acv.chart, name='chart'),
    path('accounts-ledger/periods/', acv.periods, name='periods'),
    path('accounts-ledger/periods/<int:pk>/<str:action>/', acv.period_action, name='period_action'),
]
from erp import treasury_views as trv
urlpatterns += [
    path('accounts-ledger/payments/', trv.payments, name='payments'),
    path('accounts-ledger/payments/new/<int:payee_pk>/', trv.payment_new, name='payment_new'),
    path('accounts-ledger/payments/<int:pk>/', trv.payment_detail, name='payment_detail'),
    path('accounts-ledger/payments/<int:pk>/<str:action>/', trv.payment_action, name='payment_action'),
    path('accounts-ledger/bank/', trv.bank_rec, name='bank_rec'),
    path('accounts-ledger/gst/', trv.gst_summary, name='gst_summary'),
    path('accounts-ledger/assets/', trv.fixed_assets, name='fixed_assets'),
    path('accounts-ledger/cash-flow/', trv.cash_flow, name='cash_flow'),
]

from erp import closing_views as clv
urlpatterns += [
    path('accounts-ledger/periods/<int:pk>/', clv.period_detail, name='period_detail'),
    path('accounts-ledger/year-end/', clv.years, name='year_closes'),
    path('accounts-ledger/year-end/<int:pk>/', clv.year_detail, name='year_detail'),
    path('accounts-ledger/year-end/<int:pk>/<str:action>/', clv.year_action, name='year_action'),
]

from erp import crm_views as cv
urlpatterns += [
    path('crm/', cv.leads, name='crm_leads'),
    path('crm/new/', cv.lead_form, name='crm_lead_new'),
    path('crm/leads/<int:pk>/merge/', cv.lead_merge, name='crm_lead_merge'),
    path('crm/leads/<int:pk>/', cv.lead_detail, name='crm_lead_detail'),
    path('crm/leads/<int:pk>/edit/', cv.lead_form, name='crm_lead_edit'),
    path('crm/leads/<int:pk>/<str:action>/', cv.lead_action, name='crm_lead_action'),
    path('crm/onboarding/', cv.applications, name='crm_applications'),
    path('crm/onboarding/<int:pk>/', cv.application_detail, name='crm_application_detail'),
    path('crm/onboarding/<int:pk>/edit/', cv.application_edit, name='crm_application_edit'),
    path('crm/onboarding/<int:pk>/<str:action>/', cv.application_action, name='crm_application_action'),
    path('crm/documents/<int:pk>/', cv.document_file, name='crm_document_file'),
    path('crm/performance/', cv.performance, name='crm_performance'),
    path('crm/policy/', cv.policy, name='crm_policy'),
    path('crm/reviews/<int:pk>/', cv.review_detail, name='crm_review_detail'),
    path('crm/performance/<int:site_pk>/<int:owner_pk>/', cv.performance_detail, name='crm_performance_detail'),
]

from erp import scheme_views as sv
urlpatterns += [
    path('schemes/', sv.index, name='schemes'),
    path('schemes/new/', sv.edit, name='scheme_new'),
    path('schemes/versions/<int:pk>/', sv.detail, name='scheme_detail'),
    path('schemes/versions/<int:pk>/edit/', sv.edit, name='scheme_edit'),
    path('schemes/versions/<int:pk>/<str:action>/', sv.action, name='scheme_action'),
    path('schemes/calculations/<int:pk>/', sv.evaluation, name='scheme_evaluation'),
    path('schemes/calculations/<int:pk>/check/', sv.check_sources, name='scheme_check_sources'),
]
from erp import sourcing_views as scv
urlpatterns += [
    path('purchase/partners/', scv.partners, name='mfg_partners'),
    path('purchase/partners/rate/new/', scv.contract_new, name='contract_new'),
    path('purchase/partners/rate/<int:pk>/<str:decision>/', scv.contract_decide, name='contract_decide'),
    path('purchase/partners/advisor/', scv.advisor, name='sourcing_advisor'),
]
from erp import rewards_views as rwv
urlpatterns += [
    path('schemes/payouts/', rwv.payouts, name='scheme_payouts'),
    path('schemes/calculations/<int:evaluation_pk>/entitle/', rwv.batch_new, name='scheme_batch_new'),
    path('schemes/entitlements/<int:pk>/', rwv.batch_detail, name='scheme_batch'),
    path('schemes/entitlements/<int:pk>/<str:decision>/', rwv.batch_decide, name='scheme_batch_decide'),
    path('schemes/payouts/new/<int:partner_pk>/', rwv.payout_new, name='scheme_payout_new'),
    path('schemes/payouts/<int:pk>/<str:decision>/', rwv.payout_decide, name='scheme_payout_decide'),
    path('schemes/statement/<int:partner_pk>/', rwv.statement, name='scheme_statement'),
]
from erp import recognition_views as rcv
urlpatterns += [
    path('star-programmes/', rcv.programs, name='recognition'),
    path('star-programmes/<int:pk>/', rcv.program_detail, name='recognition_detail'),
    path('star-programmes/<int:pk>/<str:action>/', rcv.program_action, name='recognition_action'),
    path('star-programmes/usage/', rcv.usage, name='influencer_usage'),
]
from erp import quote_views as qtv
urlpatterns += [
    path('quotations/', qtv.quotations, name='quotations'),
    path('quotations/new/', qtv.quotation_form, name='quotation_new'),
    path('quotations/<int:pk>/', qtv.quotation_detail, name='quotation_detail'),
    path('quotations/<int:pk>/edit/', qtv.quotation_form, name='quotation_edit'),
    path('quotations/<int:pk>/do/<str:action>/', qtv.quotation_action, name='quotation_action'),
]
from erp import complaint_views as cmv
urlpatterns += [
    path('complaints/', cmv.complaints, name='complaints'),
    path('complaints/new/', cmv.complaint_new, name='complaint_new'),
    path('complaints/<int:pk>/', cmv.complaint_detail, name='complaint_detail'),
    path('capa/<int:pk>/',cmv.capa_detail,name='capa_detail'),
    path('capa/<int:pk>/<str:action>/',cmv.capa_action,name='capa_action'),
    path('complaints/<int:pk>/do/<str:action>/', cmv.complaint_action, name='complaint_action'),
]

from erp import beat_views as btv
from erp import beat_cover_views as bcv
from erp import dealer_transfer_views as dtv
urlpatterns += [
    path('territories/transfers/<int:pk>/',dtv.detail,name='dealer_transfer_detail'),
    path('territories/',btv.territories,name='territories'),
    path('territories/new/<str:kind>/',btv.master_form,name='territory_new'),
    path('territories/<str:kind>/<int:pk>/',btv.territory_action,name='territory_action'),
    path('territories/assignments/<int:pk>/transfer/',dtv.new,name='dealer_transfer_new'),
    path('beats/covers/<int:pk>/',bcv.detail,name='beat_cover_detail'),
    path('beats/covers/<int:pk>/<str:action>/',bcv.action,name='beat_cover_action'),
    path('beats/plans/<int:pk>/cover/new/',bcv.new,name='beat_cover_new'),
    path('beats/',btv.plans,name='beat_plans'),
    path('beats/new/',btv.plan_form,name='beat_new'),
    path('beats/coverage/',btv.report,name='beat_report'),
    path('beats/plans/<int:pk>/',btv.detail,name='beat_detail'),
    path('beats/plans/<int:pk>/edit/',btv.plan_form,name='beat_edit'),
    path('beats/plans/<int:pk>/<str:action>/',btv.plan_action,name='beat_action'),
    path('beats/stops/<int:pk>/outcome/',btv.outcome,name='beat_outcome'),
    path('beats/stops/<int:pk>/<str:action>/',btv.stop_action,name='beat_stop_action'),
]

from erp import project_views as pjv
urlpatterns += [
    path('projects/',pjv.index,name='projects'),
    path('projects/new/',pjv.project_form,name='project_new'),
    path('projects/<int:pk>/',pjv.detail,name='project_detail'),
    path('projects/<int:pk>/edit/',pjv.project_form,name='project_edit'),
    path('projects/<int:pk>/<str:action>/',pjv.action,name='project_action'),
]
