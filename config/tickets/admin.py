from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import TicketType, Order, Ticket, TicketWaitlist


@admin.register(TicketType)
class TicketTypeAdmin(admin.ModelAdmin):
    """
    Admin interface for Ticket Types
    """
    list_display = ['name', 'event', 'price', 'quantity_display', 'is_available', 
                   'sale_period', 'is_active', 'created_at']
    list_filter = ['is_active', 'is_visible', 'event__category', 'created_at']
    search_fields = ['name', 'event__title', 'description']
    readonly_fields = ['quantity_sold', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('event', 'name', 'description', 'display_order')
        }),
        ('Pricing', {
            'fields': ('price',)
        }),
        ('Quantity', {
            'fields': ('quantity_available', 'quantity_sold')
        }),
        ('Sales Period', {
            'fields': ('sale_start_date', 'sale_end_date')
        }),
        ('Purchase Limits', {
            'fields': ('min_purchase', 'max_purchase')
        }),
        ('Benefits', {
            'fields': ('benefits',),
            'classes': ('collapse',)
        }),
        ('Settings', {
            'fields': ('is_active', 'is_visible')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def quantity_display(self, obj):
        sold = obj.quantity_sold
        total = obj.quantity_available
        remaining = obj.quantity_remaining
        
        if obj.is_sold_out:
            color = 'red'
        elif remaining < 10:
            color = 'orange'
        else:
            color = 'green'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}/{} ({} left)</span>',
            color, sold, total, remaining
        )
    quantity_display.short_description = 'Quantity'
    
    def sale_period(self, obj):
        if obj.sale_start_date and obj.sale_end_date:
            return f"{obj.sale_start_date.strftime('%Y-%m-%d')} to {obj.sale_end_date.strftime('%Y-%m-%d')}"
        return "No restrictions"
    sale_period.short_description = 'Sales Period'


class TicketInline(admin.TabularInline):
    """
    Inline admin for tickets within orders
    """
    model = Ticket
    extra = 0
    readonly_fields = ['ticket_number', 'qr_code_preview', 'status', 'checked_in', 'created_at']
    fields = ['ticket_number', 'ticket_type', 'attendee_name', 'status', 
             'checked_in', 'qr_code_preview']
    can_delete = False
    
    def qr_code_preview(self, obj):
        if obj.qr_code:
            return mark_safe(f'<img src="{obj.qr_code.url}" width="50" height="50" />')
        return "No QR Code"
    qr_code_preview.short_description = 'QR Code'


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Admin interface for Orders
    """
    list_display = ['order_number', 'user_email', 'event', 'total_tickets', 
                   'total_amount', 'status', 'created_at']
    list_filter = ['status', 'event', 'created_at']
    search_fields = ['order_number', 'user__email', 'billing_email', 'billing_name']
    readonly_fields = ['order_number', 'created_at', 'updated_at', 'completed_at', 
                      'cancelled_at', 'order_summary']
    date_hierarchy = 'created_at'
    inlines = [TicketInline]
    
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'user', 'event', 'status')
        }),
        ('Pricing', {
            'fields': ('subtotal', 'service_fee', 'processing_fee', 'total_amount', 'currency')
        }),
        ('Customer Information', {
            'fields': ('billing_name', 'billing_email', 'billing_phone')
        }),
        ('Additional Information', {
            'fields': ('special_requests', 'notes'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('Summary', {
            'fields': ('order_summary',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'completed_at', 'cancelled_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_completed', 'mark_as_cancelled', 'export_orders']
    
    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'User'
    user_email.admin_order_field = 'user__email'
    
    def order_summary(self, obj):
        html = f"""
        <div style="background: #f8f9fa; padding: 15px; border-radius: 5px;">
            <h3>Order Summary</h3>
            <p><strong>Order Number:</strong> {obj.order_number}</p>
            <p><strong>Total Tickets:</strong> {obj.total_tickets}</p>
            <p><strong>Subtotal:</strong> ${obj.subtotal}</p>
            <p><strong>Service Fee:</strong> ${obj.service_fee}</p>
            <p><strong>Processing Fee:</strong> ${obj.processing_fee}</p>
            <p><strong>Total:</strong> <span style="font-size: 18px; color: green;">${obj.total_amount}</span></p>
            <p><strong>Status:</strong> <span style="color: {'green' if obj.is_completed else 'orange'};">{obj.get_status_display()}</span></p>
        </div>
        """
        return mark_safe(html)
    order_summary.short_description = 'Summary'
    
    def mark_as_completed(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(status='PENDING').update(
            status='COMPLETED',
            completed_at=timezone.now()
        )
        self.message_user(request, f'{updated} order(s) marked as completed.')
    mark_as_completed.short_description = 'Mark as Completed'
    
    def mark_as_cancelled(self, request, queryset):
        from django.utils import timezone
        updated = queryset.exclude(status__in=['CANCELLED', 'REFUNDED']).update(
            status='CANCELLED',
            cancelled_at=timezone.now()
        )
        self.message_user(request, f'{updated} order(s) cancelled.')
    mark_as_cancelled.short_description = 'Cancel Orders'
    
    def export_orders(self, request, queryset):
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="orders.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Order Number', 'User', 'Event', 'Status', 'Total', 'Date'])
        
        for order in queryset:
            writer.writerow([
                order.order_number,
                order.user.email,
                order.event.title,
                order.status,
                order.total_amount,
                order.created_at.strftime('%Y-%m-%d %H:%M')
            ])
        
        return response
    export_orders.short_description = 'Export to CSV'


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    """
    Admin interface for Tickets
    """
    list_display = ['ticket_number', 'attendee_name', 'event', 'ticket_type', 
                   'status', 'checked_in', 'qr_preview', 'created_at']
    list_filter = ['status', 'checked_in', 'event', 'ticket_type', 'created_at']
    search_fields = ['ticket_number', 'attendee_name', 'attendee_email', 
                    'user__email', 'qr_code_data']
    readonly_fields = ['ticket_number', 'qr_code_data', 'qr_code_preview_large','created_at', 'updated_at', 'checked_in_at', 'transferred_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Ticket Information', {
            'fields': ('ticket_number', 'order', 'ticket_type', 'event', 'status')
        }),
        ('Attendee Information', {
            'fields': ('user', 'attendee_name', 'attendee_email', 'attendee_phone')
        }),
        ('QR Code', {
            'fields': ('qr_code_data', 'qr_code', 'qr_code_preview_large')
        }),
        ('Check-in Information', {
            'fields': ('checked_in', 'checked_in_at', 'checked_in_by')
        }),
        ('Transfer Information', {
            'fields': ('transferred_to', 'transferred_at'),
            'classes': ('collapse',)
        }),
        ('Additional Information', {
            'fields': ('seat_number', 'special_requirements', 'notes'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_checked_in', 'mark_as_active', 'regenerate_qr_codes', 'export_tickets']
    
    def qr_preview(self, obj):
        if obj.qr_code:
            return mark_safe(f'<img src="{obj.qr_code.url}" width="40" height="40" />')
        return "No QR"
    qr_preview.short_description = 'QR'
    
    def qr_code_preview_large(self, obj):
        if obj.qr_code:
            return mark_safe(f'<img src="{obj.qr_code.url}" width="200" height="200" />')
        return "No QR Code generated"
    qr_code_preview_large.short_description = 'QR Code Preview'
    
    def mark_as_checked_in(self, request, queryset):
        from django.utils import timezone
        updated = 0
        for ticket in queryset:
            if ticket.is_valid:
                ticket.check_in(staff_user=request.user)
                updated += 1
        self.message_user(request, f'{updated} ticket(s) checked in.')
    mark_as_checked_in.short_description = 'Check In Selected Tickets'
    
    def mark_as_active(self, request, queryset):
        updated = queryset.update(status='ACTIVE', checked_in=False)
        self.message_user(request, f'{updated} ticket(s) marked as active.')
    mark_as_active.short_description = 'Mark as Active'
    
    def regenerate_qr_codes(self, request, queryset):
        count = 0
        for ticket in queryset:
            ticket.qr_code.delete()
            ticket.generate_qr_code()
            count += 1
        self.message_user(request, f'Regenerated QR codes for {count} ticket(s).')
    regenerate_qr_codes.short_description = 'Regenerate QR Codes'
    
    def export_tickets(self, request, queryset):
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="tickets.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Ticket Number', 'Attendee', 'Email', 'Event', 'Type', 
                        'Status', 'Checked In', 'Date'])
        
        for ticket in queryset:
            writer.writerow([
                ticket.ticket_number,
                ticket.attendee_name,
                ticket.attendee_email,
                ticket.event.title,
                ticket.ticket_type.name,
                ticket.status,
                'Yes' if ticket.checked_in else 'No',
                ticket.created_at.strftime('%Y-%m-%d %H:%M')
            ])
        
        return response
    export_tickets.short_description = 'Export to CSV'


@admin.register(TicketWaitlist)
class TicketWaitlistAdmin(admin.ModelAdmin):
    """
    Admin interface for Ticket Waitlist
    """
    list_display = ['user', 'event', 'ticket_type', 'quantity_requested', 'notified', 'converted', 'created_at']
    list_filter = ['notified', 'converted', 'event', 'created_at']
    search_fields = ['useremail', 'email', 'eventtitle']
    readonly_fields = ['created_at', 'notified_at', 'converted_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Waitlist Information', {
            'fields': ('event', 'ticket_type', 'user', 'quantity_requested')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone')
        }),
        ('Status', {
            'fields': ('notified', 'notified_at', 'converted', 'converted_at')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        }),
    )
    
    actions = ['notify_waitlist', 'mark_as_converted']
    
    def notify_waitlist(self, request, queryset):
        # TODO: Implement email notification
        updated = queryset.filter(notified=False).update(notified=True)
        self.message_user(request, f'{updated} user(s) notified.')
    notify_waitlist.short_description = 'Notify Selected Users'
    
    def mark_as_converted(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(converted=True, converted_at=timezone.now())
        self.message_user(request, f'{updated} waitlist entry marked as converted.')
    mark_as_converted.short_description = 'Mark as Converted'