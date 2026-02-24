
# Register your models here.
from django.contrib import admin
from .models import Event, Category, FavoriteEvent


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon', 'is_active') # Added 'icon'
    prepopulated_fields = {'slug': ('name',)}
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'host', 'status', 'start_datetime', 'total_capacity')
    list_filter = ('status', 'event_type', 'category')
    search_fields = ('title', 'description', 'city')
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'start_datetime'

admin.site.register(FavoriteEvent)