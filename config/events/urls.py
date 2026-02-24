from django.urls import path
from . import views

app_name = 'events'

urlpatterns = [
    # Public Browsing
    path('', views.home, name='home'),
    path('browse/', views.browse_events, name='browse'),
    path('home/', views.home, name='home'),
    path('search/', views.search_events, name='search'),
    path('category/<slug:slug>/', views.category_events, name='category'),
    path('event/<slug:slug>/', views.event_detail, name='detail'),
    
    # Host Management
    path('create/', views.create_event, name='create'),
    path('edit/<slug:slug>/', views.edit_event, name='edit'),
    path('delete/<slug:slug>/', views.delete_event, name='delete'),
    path('managed/', views.my_events, name='my_events'),
    
    # Attendee Interactions
    path('favorite/<slug:slug>/toggle/', views.toggle_favorite, name='toggle_favorite'),
    path('favorites/', views.favorite_events, name='favorite_events'),
    
    # Reviews
    path('event/<slug:slug>/reviews/', views.event_reviews, name='reviews'),
    path('event/<slug:slug>/add-review/', views.add_review, name='add_review'),
    path('favorites/', views.favorite_events, name='favorites'),
]