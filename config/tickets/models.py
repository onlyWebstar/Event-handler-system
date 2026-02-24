from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
import uuid
import qrcode
from io import BytesIO
from django.core.files import File
from PIL import Image


class TicketType(models.Model):
    """
    Different ticket types for an event (General, VIP, Early Bird, etc.)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event = models.ForeignKey(
        'events.Event',
        on_delete=models.CASCADE,
        related_name='ticket_types'
    )
    name = models.CharField(
        max_length=100,
        help_text='e.g., General Admission, VIP, Early Bird'
    )
    description = models.TextField(blank=True)
    
    # Pricing
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='Price per ticket (0 for free)'
    )
    
    # Quantity
    quantity_available = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        help_text='Total tickets available for this type'
    )
    quantity_sold = models.PositiveIntegerField(default=0)
    
    # Sales Period
    sale_start_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When this ticket type goes on sale'
    )
    sale_end_date = models.DateTimeField(
        null=True,
        blank=True,
        help_text='When sales for this ticket type end'
    )
    
    # Limits
    min_purchase = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text='Minimum tickets per order'
    )
    max_purchase = models.PositiveIntegerField(
        default=10,
        validators=[MinValueValidator(1)],
        help_text='Maximum tickets per order'
    )
    
    # Features/Benefits
    benefits = models.JSONField(
        default=list,
        blank=True,
        help_text='List of benefits for this ticket type'
    )
    
    # Settings
    is_active = models.BooleanField(default=True)
    is_visible = models.BooleanField(
        default=True,
        help_text='Show this ticket type to users'
    )
    display_order = models.PositiveIntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Ticket Type'
        verbose_name_plural = 'Ticket Types'
        ordering = ['display_order', 'price']
        indexes = [
            models.Index(fields=['event', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.event.title} - {self.name} (${self.price})"
    
    @property
    def is_available(self):
        """Check if tickets are still available"""
        if not self.is_active or not self.is_visible:
            return False
        
        if self.is_sold_out:
            return False
        
        now = timezone.now()
        if self.sale_start_date and now < self.sale_start_date:
            return False
        
        if self.sale_end_date and now > self.sale_end_date:
            return False
        
        return True
    
    @property
    def is_sold_out(self):
        """Check if all tickets are sold"""
        return self.quantity_sold >= self.quantity_available
    
    @property
    def quantity_remaining(self):
        """Get number of tickets remaining"""
        return max(0, self.quantity_available - self.quantity_sold)
    
    @property
    def is_free(self):
        """Check if ticket is free"""
        return self.price == 0


class Order(models.Model):
    """
    Customer order containing one or more tickets
    """
    class OrderStatus(models.TextChoices):
        PENDING = 'PENDING', _('Pending Payment')
        PROCESSING = 'PROCESSING', _('Processing')
        COMPLETED = 'COMPLETED', _('Completed')
        CANCELLED = 'CANCELLED', _('Cancelled')
        REFUNDED = 'REFUNDED', _('Refunded')
        FAILED = 'FAILED', _('Failed')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_number = models.CharField(max_length=20, unique=True, editable=False)
    
    # Customer
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders'
    )
    event = models.ForeignKey(
        'events.Event',
        on_delete=models.CASCADE,
        related_name='orders'
    )
    
    # Order Details
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING
    )
    
    # Pricing
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text='Total before fees'
    )
    service_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text='Platform service fee'
    )
    processing_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text='Payment processing fee'
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00,
        help_text='Total amount paid'
    )
    currency = models.CharField(max_length=3, default='USD')
    
    # Customer Info
    billing_name = models.CharField(max_length=200)
    billing_email = models.EmailField()
    billing_phone = models.CharField(max_length=20, blank=True)
    
    # Additional Info
    special_requests = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    class Meta:
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['event', 'status']),
            models.Index(fields=['order_number']),
        ]
    
    def __str__(self):
        return f"Order {self.order_number} - {self.user.email}"
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            # Generate unique order number
            import random
            import string
            while True:
                order_num = 'ET' + ''.join(random.choices(string.digits, k=8))
                if not Order.objects.filter(order_number=order_num).exists():
                    self.order_number = order_num
                    break
        super().save(*args, **kwargs)
    
    @property
    def total_tickets(self):
        """Get total number of tickets in order"""
        return self.tickets.count()
    
    @property
    def is_completed(self):
        """Check if order is completed"""
        return self.status == self.OrderStatus.COMPLETED
    
    @property
    def can_be_cancelled(self):
        """Check if order can be cancelled"""
        if self.status in [self.OrderStatus.CANCELLED, self.OrderStatus.REFUNDED]:
            return False
        
        # Check if event has already passed
        if self.event.end_datetime < timezone.now():
            return False
        
        return True


class Ticket(models.Model):
    """
    Individual ticket for an attendee
    """
    class TicketStatus(models.TextChoices):
        ACTIVE = 'ACTIVE', _('Active')
        USED = 'USED', _('Used/Checked In')
        CANCELLED = 'CANCELLED', _('Cancelled')
        TRANSFERRED = 'TRANSFERRED', _('Transferred')
        EXPIRED = 'EXPIRED', _('Expired')
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(max_length=20, unique=True, editable=False)
    
    # Relations
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='tickets'
    )
    ticket_type = models.ForeignKey(
        TicketType,
        on_delete=models.PROTECT,
        related_name='tickets'
    )
    event = models.ForeignKey(
        'events.Event',
        on_delete=models.CASCADE,
        related_name='tickets'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tickets'
    )
    
    # Ticket Details
    status = models.CharField(
        max_length=20,
        choices=TicketStatus.choices,
        default=TicketStatus.ACTIVE
    )
    
    # Attendee Info (can be different from purchaser)
    attendee_name = models.CharField(max_length=200)
    attendee_email = models.EmailField()
    attendee_phone = models.CharField(max_length=20, blank=True)
    
    # QR Code
    qr_code = models.ImageField(
        upload_to='tickets/qr_codes/',
        blank=True,
        null=True
    )
    qr_code_data = models.CharField(
        max_length=255,
        unique=True,
        editable=False,
        help_text='Unique data encoded in QR code'
    )
    
    # Check-in Information
    checked_in = models.BooleanField(default=False)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    checked_in_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='checked_in_tickets',
        help_text='Staff member who checked in this ticket'
    )
    
    # Transfer Information
    transferred_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='received_tickets'
    )
    transferred_at = models.DateTimeField(null=True, blank=True)
    
    # Additional Data
    seat_number = models.CharField(max_length=50, blank=True)
    special_requirements = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['event', 'status']),
            models.Index(fields=['ticket_number']),
            models.Index(fields=['qr_code_data']),
        ]
    
    def __str__(self):
        return f"Ticket {self.ticket_number} - {self.attendee_name}"
    
    def save(self, *args, **kwargs):
        if not self.ticket_number:
            # Generate unique ticket number
            import random
            import string
            while True:
                ticket_num = 'TKT' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))
                if not Ticket.objects.filter(ticket_number=ticket_num).exists():
                    self.ticket_number = ticket_num
                    break
        
        if not self.qr_code_data:
            # Generate unique QR code data
            self.qr_code_data = str(uuid.uuid4())
        
        super().save(*args, **kwargs)
        
        # Generate QR code if not exists
        if not self.qr_code:
            self.generate_qr_code()
    
    def generate_qr_code(self):
        """Generate QR code for ticket"""
        # Create QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        
        # QR code data includes ticket validation URL
        qr_data = f"{settings.SITE_URL}/tickets/validate/?code={self.qr_code_data}"
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to PIL Image
        img = img.convert('RGB')
        
        # Save to BytesIO
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        # Save to model
        filename = f'ticket_{self.ticket_number}_qr.png'
        self.qr_code.save(filename, File(buffer), save=False)
        
        # Save without triggering save() again
        Ticket.objects.filter(pk=self.pk).update(qr_code=self.qr_code)
    
    @property
    def is_valid(self):
        """Check if ticket is valid for use"""
        if self.status != self.TicketStatus.ACTIVE:
            return False
        
        if self.checked_in:
            return False
        
        # Check if event has ended
        if self.event.end_datetime < timezone.now():
            return False
        
        return True
    
    @property
    def can_be_transferred(self):
        """Check if ticket can be transferred"""
        if self.status != self.TicketStatus.ACTIVE:
            return False
        
        if self.checked_in:
            return False
        
        # Check if event has already started
        if self.event.start_datetime < timezone.now():
            return False
        
        return True
    
    def check_in(self, staff_user=None):
        """Mark ticket as checked in"""
        if not self.is_valid:
            return False, "Ticket is not valid"
        
        self.checked_in = True
        self.checked_in_at = timezone.now()
        self.checked_in_by = staff_user
        self.status = self.TicketStatus.USED
        self.save()
        
        return True, "Ticket checked in successfully"
    
    def transfer(self, new_user):
        """Transfer ticket to another user"""
        if not self.can_be_transferred:
            return False, "Ticket cannot be transferred"
        
        self.transferred_to = new_user
        self.transferred_at = timezone.now()
        self.user = new_user
        self.attendee_name = new_user.get_full_name()
        self.attendee_email = new_user.email
        self.status = self.TicketStatus.TRANSFERRED
        self.save()
        
        return True, "Ticket transferred successfully"


class TicketWaitlist(models.Model):
    """
    Waitlist for sold-out tickets
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    event = models.ForeignKey(
        'events.Event',
        on_delete=models.CASCADE,
        related_name='waitlist_entries'
    )
    ticket_type = models.ForeignKey(
        TicketType,
        on_delete=models.CASCADE,
        related_name='waitlist_entries',
        null=True,
        blank=True
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='waitlist_entries'
    )
    
    quantity_requested = models.PositiveIntegerField(default=1)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    
    notified = models.BooleanField(default=False)
    notified_at = models.DateTimeField(null=True, blank=True)
    
    converted = models.BooleanField(
        default=False,
        help_text='User purchased tickets after being notified'
    )
    converted_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Ticket Waitlist Entry'
        verbose_name_plural = 'Ticket Waitlist Entries'
        ordering = ['created_at']
        unique_together = ['event', 'user', 'ticket_type']
    
    def __str__(self):
        return f"{self.user.email} - {self.event.title}"