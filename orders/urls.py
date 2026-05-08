from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('api/update-status/', views.api_update_status, name='update_status'),
    path('checkout/<int:order_id>/', views.checkout_page, name='checkout_page'),
    path('payment/callback/', views.iyzico_callback, name='iyzico_callback'),
    path('invoice/<int:order_id>/', views.invoice_page, name='invoice_page'),
    path('reports/', views.financial_report, name='financial_report'),
]
