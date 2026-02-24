# tickets/urls.py
from django.urls import path
from tickets import views

app_name = 'tickets'

urlpatterns = [
    # Ticket Purchase
    path('event/<slug:event_slug>/tickets/', views.select_tickets, name='select'),
    path('checkout/', views.checkout, name='checkout'),
    path('order/<uuid:order_id>/success/', views.order_success, name='success'),
    
    # My Tickets
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('ticket/<uuid:ticket_id>/', views.ticket_detail, name='detail'),
    path('ticket/<uuid:ticket_id>/download/', views.download_ticket, name='download'),
    path('ticket/<uuid:ticket_id>/transfer/', views.transfer_ticket, name='transfer'),
    
    # Validation (Host)
    path('validate/', views.validate_ticket, name='validate'),
    path('scan/', views.scan_qr, name='scan'),
]
