from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home
    path('', views.home, name='home'),
    
    # Authentication (Google OAuth only)
    path('login/', auth_views.LoginView.as_view(template_name='metro/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Passenger URLs
    path('dashboard/', views.passenger_dashboard, name='passenger_dashboard'),
    path('buy-ticket/', views.buy_ticket, name='buy_ticket'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('tickets/', views.view_tickets, name='view_tickets'),
    path('add-balance/', views.add_balance, name='add_balance'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    
    # Scanner URLs
    path('scanner/', views.scanner_dashboard, name='scanner_dashboard'),
    path('scanner/scan/', views.scan_ticket, name='scan_ticket'),
    path('scanner/offline-ticket/', views.create_offline_ticket, name='create_offline_ticket'),
    
    # Admin URLs (custom admin panel, not Django admin)
    path('metro-admin/login/', views.admin_login, name='admin_login'),
    path('metro-admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('metro-admin/stations/', views.admin_stations, name='admin_stations'),
    path('metro-admin/users/', views.admin_users, name='admin_users'),
    path('metro-admin/add-station/', views.add_station, name='add_station'),
    path('metro-admin/add-line/', views.add_line, name='add_line'),
    path('metro-admin/manage-services/', views.manage_services, name='manage_services'),
    path('metro-admin/footfall/', views.view_footfall, name='view_footfall'),
]
