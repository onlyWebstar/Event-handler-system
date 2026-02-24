# payments/urls.py
from django.urls import path
from payments import views

app_name = 'payments'

urlpatterns = [
    # Stripe
    path('create-payment-intent/', views.create_payment_intent, name='create_payment_intent'),
    path('webhook/', views.stripe_webhook, name='webhook'),
    
    # Payment History
    path('history/', views.payment_history, name='history'),
    path('receipt/<uuid:payment_id>/', views.payment_receipt, name='receipt'),
    
    # Refunds
    path('refund/<uuid:payment_id>/', views.request_refund, name='refund'),
]
