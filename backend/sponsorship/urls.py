"""URL routes for the Sponsored Access API."""

from django.urls import path

from . import views

app_name = 'sponsorship'

urlpatterns = [
    path('health/', views.health, name='health'),
    path('privacy/', views.privacy, name='privacy'),
    path('offers/', views.offers, name='offers'),
    path('offers/<int:pk>/accept/', views.accept_offer, name='offer-accept'),
    path('offers/<int:pk>/decline/', views.decline_offer, name='offer-decline'),
    path('my-access/', views.my_access, name='my-access'),
    path('sessions/<int:pk>/stop/', views.stop_session, name='session-stop'),
    path('sessions/<int:pk>/scope/', views.update_scope, name='session-scope'),
    path('sessions/<int:pk>/usage/', views.record_usage, name='session-usage'),
    path('sessions/<int:pk>/browse/', views.browse, name='session-browse'),
    path('sponsor/dashboard/', views.sponsor_dashboard, name='sponsor-dashboard'),
    path('campaigns/', views.campaigns, name='campaigns'),
    path('sponsors/', views.sponsors, name='sponsors'),
    path('isp/dashboard/', views.isp_dashboard, name='isp-dashboard'),
    path('support/tickets/', views.support_tickets, name='support-tickets'),
    path('vouchers/', views.vouchers, name='vouchers'),
    path('vouchers/redeem/', views.redeem_voucher_view, name='voucher-redeem'),
    path('requests/', views.sponsor_requests, name='sponsor-requests'),
    path('requests/<int:pk>/decide/', views.decide_sponsor_request, name='sponsor-request-decide'),
    path('availability/', views.report_availability, name='report-availability'),
    path('transfers/', views.data_transfers, name='data-transfers'),
    path('emergency/', views.emergency_access, name='emergency-access'),
    path('export/csv/', views.export_csv, name='export-csv'),
]
