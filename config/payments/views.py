from django.shortcuts import render

# Create your views here.
# payments/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

@login_required
def create_payment_intent(request):
    """Create Stripe payment intent"""
    if request.method == 'POST':
        # TODO: Implement Stripe payment intent
        return JsonResponse({'clientSecret': 'test_secret'})
    return JsonResponse({'error': 'Invalid method'}, status=400)

@csrf_exempt
def stripe_webhook(request):
    """Handle Stripe webhooks"""
    # TODO: Implement webhook handling
    return JsonResponse({'status': 'success'})

@login_required
def payment_history(request):
    """User payment history"""
    return render(request, 'payments/history.html')

@login_required
def payment_receipt(request, payment_id):
    """Payment receipt"""
    return render(request, 'payments/receipt.html')

@login_required
def request_refund(request, payment_id):
    """Request refund"""
    if request.method == 'POST':
        messages.success(request, 'Refund request submitted!')
        return redirect('payments:history')
    return render(request, 'payments/refund.html')
