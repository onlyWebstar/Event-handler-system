from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

class User(AbstractUser):
    """
    Custom User model supporting different roles (Host, Attendee, Admin)
    and extended profile information as required by the views.
    """
    
    class UserRole(models.TextChoices):
        ADMIN = 'ADMIN', _('Admin')
        HOST = 'HOST', _('Host')
        ATTENDEE = 'ATTENDEE', _('Attendee')

    # Role definition
    role = models.CharField(
        max_length=50, 
        choices=UserRole.choices, 
        default=UserRole.ATTENDEE
    )

    # common profile fields referenced in edit_profile view
    profile_picture = models.ImageField(
        upload_to='profile_pics/', 
        null=True, 
        blank=True
    )
    phone_number = models.CharField(max_length=20, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)

    # Email verification fields referenced in verify_email view
    is_email_verified = models.BooleanField(default=False)
    email_verification_token = models.CharField(max_length=200, blank=True)

    # Enforce email uniqueness since it's used for login
    email = models.EmailField(_('email address'), unique=True)

    def __str__(self):
        return self.username

    @property
    def is_host(self):
        """Helper to check if user is a host"""
        return self.role == self.UserRole.HOST

    @property
    def is_attendee(self):
        """Helper to check if user is an attendee"""
        return self.role == self.UserRole.ATTENDEE


class HostProfile(models.Model):
    """
    Profile specific to Event Organizers/Hosts.
    Stores organization details and verification info.
    """
    ORGANIZATION_TYPES = (
        ('INDIVIDUAL', 'Individual'),
        ('COMPANY', 'Company/Corporation'),
        ('NON_PROFIT', 'Non-Profit Organization'),
        ('COMMUNITY', 'Community Group'),
    )

    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='host_profile'
    )
    organization_name = models.CharField(max_length=200)
    organization_type = models.CharField(
        max_length=50, 
        choices=ORGANIZATION_TYPES, 
        default='INDIVIDUAL'
    )
    
    # Optional fields for host credibility
    website = models.URLField(blank=True)
    is_verified_host = models.BooleanField(default=False)

    @property
    def total_tickets_sold(self):
        """Calculate total tickets sold across all host's events"""
        from tickets.models import Ticket
        return Ticket.objects.filter(
            event__host=self.user,
            status='ACTIVE'
        ).count()

    @property
    def rating(self):
        """Average rating for this host (placeholder for future reviews feature)"""
        # TODO: Implement when reviews feature is added
        return "N/A"

    def __str__(self):
        return f"{self.organization_name} ({self.user.username})"


class AttendeeProfile(models.Model):
    """
    Profile specific to regular Event Attendees.
    Can store preferences, saved locations, etc.
    """
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='attendee_profile'
    )
    
    # Fields for personalization mentioned in description (Discover Events)
    interests = models.TextField(
        blank=True, 
        help_text="Comma-separated list of interests (e.g., Music, Tech, Art)"
    )
    receive_marketing_emails = models.BooleanField(default=True)

    def __str__(self):
        return f"Attendee Profile for {self.user.username}"