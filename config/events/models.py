from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _

class Category(models.Model):
    """
    Event categories (e.g., Music, Tech, Sports)
    """
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, blank=True, help_text="FontAwesome icon class")
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True, help_text="Brief description of this category")

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

class Event(models.Model):
    """
    Core Event model storing details, venue, and status.
    """
    class EventStatus(models.TextChoices):
        DRAFT = 'DRAFT', _('Draft')
        PUBLISHED = 'PUBLISHED', _('Published')
        CANCELED = 'CANCELED', _('Canceled')
        COMPLETED = 'COMPLETED', _('Completed')

    class EventType(models.TextChoices):
        IN_PERSON = 'IN_PERSON', _('In-Person')
        VIRTUAL = 'VIRTUAL', _('Virtual')
        HYBRID = 'HYBRID', _('Hybrid')

    # Relationships
    host = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='organized_events'
    )
    category = models.ForeignKey(
        Category, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='events'
    )

    # Basic Info
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField()
    banner_image = models.ImageField(upload_to='event_banners/', null=True, blank=True)
    
    # Date & Venue
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    event_type = models.CharField(
        max_length=20, 
        choices=EventType.choices, 
        default=EventType.IN_PERSON
    )
    venue_name = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    
    # Capacity & Pricing
    total_capacity = models.PositiveIntegerField()
    is_free = models.BooleanField(default=False)
    
    # Status & Analytics (Referenced in views.py)
    status = models.CharField(
        max_length=20, 
        choices=EventStatus.choices, 
        default=EventStatus.DRAFT
    )
    is_featured = models.BooleanField(default=False)
    view_count = models.PositiveIntegerField(default=0)
    favorite_count = models.PositiveIntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def thumbnail_image(self):
        """Alias for banner_image for backward compatibility"""
        return self.banner_image

    @property
    def tickets_sold(self):
        """Calculate total tickets sold for this event"""
        return self.tickets.filter(status='ACTIVE').count()

    @property
    def min_price(self):
        """Get minimum ticket price for this event"""
        from tickets.models import TicketType
        ticket_types = self.ticket_types.filter(is_active=True, is_visible=True)
        if not ticket_types.exists():
            return None
        prices = ticket_types.values_list('price', flat=True)
        min_val = min(prices)
        return min_val if min_val > 0 else None  # Return None if free

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class FavoriteEvent(models.Model):
    """
    M2M helper for Attendees to save/bookmark events.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='favorites'
    )
    event = models.ForeignKey(
        Event, 
        on_delete=models.CASCADE, 
        related_name='favorited_by'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event')

    def __str__(self):
        return f"{self.user.username} favorited {self.event.title}"