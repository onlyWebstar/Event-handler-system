

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import Event, Category, FavoriteEvent
# In events/views.py and accounts/views.py
from django.utils import timezone

def home(request):
    """
    Homepage with featured and upcoming events
    """
    featured_events = Event.objects.filter(
        status=Event.EventStatus.PUBLISHED,
        is_featured=True,
        start_datetime__gt=timezone.now()
    ).order_by('start_datetime')[:6]
    
    upcoming_events = Event.objects.filter(
        status=Event.EventStatus.PUBLISHED,
        start_datetime__gt=timezone.now()
    ).order_by('start_datetime')[:8]
    
    categories = Category.objects.filter(is_active=True)
    
    context = {
        'featured_events': featured_events,
        'upcoming_events': upcoming_events,
        'categories': categories,
    }
    return render(request, 'events/home.html', context)


def browse_events(request):
    """
    Browse all events with filters
    """
    events = Event.objects.filter(
        status=Event.EventStatus.PUBLISHED
    ).order_by('start_datetime')
    
    # Filters
    category = request.GET.get('category')
    event_type = request.GET.get('type')
    city = request.GET.get('city')
    date_filter = request.GET.get('date')
    
    if category:
        events = events.filter(category__slug=category)
    
    if event_type:
        events = events.filter(event_type=event_type)
    
    if city:
        events = events.filter(city__icontains=city)
    
    if date_filter == 'today':
        events = events.filter(start_datetime__date=timezone.now().date())
    elif date_filter == 'week':
        week_later = timezone.now() + timezone.timedelta(days=7)
        events = events.filter(start_datetime__lte=week_later)
    elif date_filter == 'month':
        month_later = timezone.now() + timezone.timedelta(days=30)
        events = events.filter(start_datetime__lte=month_later)
    
    categories = Category.objects.filter(is_active=True)
    
    context = {
        'events': events,
        'categories': categories,
    }
    return render(request, 'events/browse.html', context)


def search_events(request):
    """
    Search events
    """
    query = request.GET.get('q', '')
    
    if query:
        events = Event.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(venue_name__icontains=query) |
            Q(city__icontains=query),
            status=Event.EventStatus.PUBLISHED
        ).order_by('start_datetime')
    else:
        events = Event.objects.none()
    
    context = {
        'events': events,
        'query': query,
    }
    return render(request, 'events/search_results.html', context)


def category_events(request, slug):
    """
    Events by category
    """
    category = get_object_or_404(Category, slug=slug, is_active=True)
    events = Event.objects.filter(
        category=category,
        status=Event.EventStatus.PUBLISHED
    ).order_by('start_datetime')
    
    context = {
        'category': category,
        'events': events,
    }
    return render(request, 'events/category.html', context)


def event_detail(request, slug):
    """
    Event detail page
    """
    event = get_object_or_404(Event, slug=slug)
    
    # Increment view count
    event.view_count += 1
    event.save(update_fields=['view_count'])
    
    # Check if user favorited
    is_favorited = False
    if request.user.is_authenticated:
        is_favorited = FavoriteEvent.objects.filter(
            user=request.user,
            event=event
        ).exists()
    
    context = {
        'event': event,
        'is_favorited': is_favorited,
    }
    return render(request, 'events/detail.html', context)


@login_required
def create_event(request):
    """
    Create new event (Host only)
    """
    if not request.user.is_host:
        messages.error(request, 'Only hosts can create events.')
        return redirect('events:home')
    
    if request.method == 'POST':
        # Create event
        event = Event.objects.create(
            host=request.user,
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            category_id=request.POST.get('category'),
            start_datetime=request.POST.get('start_datetime'),
            end_datetime=request.POST.get('end_datetime'),
            event_type=request.POST.get('event_type'),
            venue_name=request.POST.get('venue_name', ''),
            city=request.POST.get('city', ''),
            country=request.POST.get('country', ''),
            total_capacity=request.POST.get('total_capacity'),
            is_free=request.POST.get('is_free') == 'on',
            # Determine status based on which button was clicked
            action = request.POST.get('action', 'draft'),
            status = Event.EventStatus.PUBLISHED if action == 'publish' else Event.EventStatus.DRAFT
        )
        
        if 'banner_image' in request.FILES:
            event.banner_image = request.FILES['banner_image']
            event.save()
        
        if status == Event.EventStatus.PUBLISHED:
            messages.success(request, f'Event "{event.title}" created and published successfully!')
        else:
            messages.success(request, f'Event "{event.title}" saved as draft.')
        return redirect('events:edit', slug=event.slug)
    
    categories = Category.objects.filter(is_active=True)
    context = {'categories': categories}
    return render(request, 'events/create.html', context)


@login_required
def edit_event(request, slug):
    """
    Edit event (Host only)
    """
    event = get_object_or_404(Event, slug=slug)
    
    if event.host != request.user and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to edit this event.')
        return redirect('events:detail', slug=slug)
    
    if request.method == 'POST':
        # Update event
        event.title = request.POST.get('title')
        event.description = request.POST.get('description')
        event.category_id = request.POST.get('category')
        event.start_datetime = request.POST.get('start_datetime')
        event.end_datetime = request.POST.get('end_datetime')
        event.event_type = request.POST.get('event_type')
        event.venue_name = request.POST.get('venue_name', '')
        event.city = request.POST.get('city', '')
        event.country = request.POST.get('country', '')
        event.total_capacity = request.POST.get('total_capacity')
        event.is_free = request.POST.get('is_free') == 'on'
        event.status = request.POST.get('status', event.status)  # Handle status dropdown
        
        if 'banner_image' in request.FILES:
            event.banner_image = request.FILES['banner_image']
        
        event.save()
        messages.success(request, 'Event updated successfully!')
        return redirect('events:detail', slug=event.slug)
    
    categories = Category.objects.filter(is_active=True)
    context = {
        'event': event,
        'categories': categories,
    }
    return render(request, 'events/edit.html', context)


@login_required
def delete_event(request, slug):
    """
    Delete event (Host only)
    """
    event = get_object_or_404(Event, slug=slug)
    
    if event.host != request.user and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to delete this event.')
        return redirect('events:detail', slug=slug)
    
    if request.method == 'POST':
        event.delete()
        messages.success(request, 'Event deleted successfully!')
        return redirect('events:my_events')
    
    return render(request, 'events/delete_confirm.html', {'event': event})


@login_required
def my_events(request):
    """
    Host's events list
    """
    if not request.user.is_host:
        messages.error(request, 'Only hosts can view this page.')
        return redirect('events:home')
    
    events = Event.objects.filter(host=request.user).order_by('-created_at')
    
    context = {'events': events}
    return render(request, 'events/my_events.html', context)


@login_required
def toggle_favorite(request, slug):
    """
    Add/remove event from favorites
    """
    event = get_object_or_404(Event, slug=slug)
    
    favorite, created = FavoriteEvent.objects.get_or_create(
        user=request.user,
        event=event
    )
    
    if not created:
        favorite.delete()
        event.favorite_count -= 1
        messages.success(request, 'Removed from favorites.')
    else:
        event.favorite_count += 1
        messages.success(request, 'Added to favorites!')
    
    event.save(update_fields=['favorite_count'])
    return redirect('events:detail', slug=slug)


@login_required
def favorite_events(request):
    """
    User's favorite events
    """
    favorites = FavoriteEvent.objects.filter(
        user=request.user
    ).select_related('event').order_by('-created_at')
    
    context = {'favorites': favorites}
    return render(request, 'events/favorites.html', context)


@login_required
def add_review(request, slug):
    """
    Add review for event
    """
    # TODO: Implement reviews in next phase
    messages.info(request, 'Reviews feature coming soon!')
    return redirect('events:detail', slug=slug)


def event_reviews(request, slug):
    """
    View event reviews
    """
    event = get_object_or_404(Event, slug=slug)
    # TODO: Implement reviews in next phase
    return render(request, 'events/reviews.html', {'event': event})