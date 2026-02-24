"""
URL patterns for user authentication.
"""

from django.urls import path
from . import views

app_name = 'auth'

urlpatterns = [
    # Authentication URLs
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Password reset URLs
    path('password-reset/', views.password_reset_request_view, name='password-reset-request'),
    path('password-reset/<str:token>/', views.password_reset_confirm_view, name='password-reset-confirm'),
    
    # Email verification URLs
    path('verify-email/<str:token>/', views.verify_email_view, name='verify-email'),
    path('resend-verification/', views.resend_verification_view, name='resend-verification'),
    
    # Profile management
    path('profile/', views.profile_view, name='profile'),
]