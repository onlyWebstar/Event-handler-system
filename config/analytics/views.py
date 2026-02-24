from django.shortcuts import render

# Create your views here.
# analytics/views.py
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from events.models import Event
import csv

@login_required
def analytics_dashboard(request):
    """Host analytics dashboard"""
    if not request.user.is_host:
        messages.error(request, 'Access denied.')
        return redirect('events:home')
    return render(request, 'analytics/dashboard.html')

@login_required
def event_analytics(request, event_slug):
    """Event-specific analytics"""
    event = get_object_or_404(Event, slug=event_slug)
    if event.host != request.user and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('events:detail', slug=event_slug)
    
    context = {'event': event}
    return render(request, 'analytics/event.html', context)

@login_required
def guest_list(request, event_slug):
    """Event guest list"""
    event = get_object_or_404(Event, slug=event_slug)
    if event.host != request.user and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('events:detail', slug=event_slug)
    
    context = {'event': event}
    return render(request, 'analytics/guest_list.html', context)

@login_required
def export_guests(request, event_slug):
    """Export guest list as CSV"""
    event = get_object_or_404(Event, slug=event_slug)
    if event.host != request.user and not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('events:detail', slug=event_slug)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{event.slug}_guests.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Name', 'Email', 'Tickets', 'Purchase Date'])
    # TODO: Add actual guest data
    
    return response

@login_required
def check_in_report(request, event_slug):
    """Check-in report"""
    event = get_object_or_404(Event, slug=event_slug)
    context = {'event': event}
    return render(request, 'analytics/check_ins.html', context)

@login_required
def admin_analytics(request):
    """Admin-only analytics"""
    if not request.user.is_superuser:
        messages.error(request, 'Access denied.')
        return redirect('events:home')
    return render(request, 'analytics/admin.html')