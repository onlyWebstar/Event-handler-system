# analytics/urls.py
from django.urls import path
from analytics import views

app_name = 'analytics'

urlpatterns = [
    # Host Dashboard
    path('dashboard/', views.analytics_dashboard, name='dashboard'),
    path('event/<slug:event_slug>/analytics/', views.event_analytics, name='event'),
    
    # Reports
    path('event/<slug:event_slug>/guest-list/', views.guest_list, name='guest_list'),
    path('event/<slug:event_slug>/export-guests/', views.export_guests, name='export_guests'),
    path('event/<slug:event_slug>/check-ins/', views.check_in_report, name='check_ins'),
    
    # Admin Analytics
    path('admin/overview/', views.admin_analytics, name='admin_overview'),
]