from django.shortcuts import render

# Create your views here.
# tickets/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def select_tickets(request, event_slug):
    """Ticket selection page"""
    messages.info(request, 'Ticket purchasing will be available in Phase 2!')
    return redirect('events:detail', slug=event_slug)

@login_required
def checkout(request):
    """Checkout page"""
    return render(request, 'tickets/checkout.html')

@login_required
def order_success(request, order_id):
    """Order success page"""
    return render(request, 'tickets/success.html')

@login_required
def my_tickets(request):
    """User's tickets"""
    return render(request, 'tickets/my_tickets.html')

@login_required
def ticket_detail(request, ticket_id):
    """Ticket detail page"""
    return render(request, 'tickets/detail.html')

@login_required
def download_ticket(request, ticket_id):
    """Download ticket PDF"""
    messages.info(request, 'Ticket download will be available in Phase 2!')
    return redirect('tickets:my_tickets')

@login_required
def transfer_ticket(request, ticket_id):
    """Transfer ticket"""
    return render(request, 'tickets/transfer.html')

@login_required
def validate_ticket(request):
    """Validate ticket"""
    return render(request, 'tickets/validate.html')

@login_required
def scan_qr(request):
    """QR scanner"""
    return render(request, 'tickets/scan.html')