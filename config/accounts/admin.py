
# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, HostProfile, AttendeeProfile

# This allows you to view the custom fields (like role) in the admin
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Fields', {'fields': ('role', 'profile_picture', 'bio', 'city')}),
    )

admin.site.register(User, CustomUserAdmin)
admin.site.register(HostProfile)
admin.site.register(AttendeeProfile)