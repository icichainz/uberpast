"""
Authentication views for UberPast.
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.urls import reverse
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.utils import timezone

from .forms import (
    UserRegistrationForm, 
    UserLoginForm, 
    PasswordResetRequestForm, 
    PasswordResetConfirmForm,
    ProfileUpdateForm
)
from .models import User, PasswordResetToken


def register_view(request):
    """User registration view with HTMX support."""
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        
        if form.is_valid():
            user = form.save()
            
            # Send verification email
            send_verification_email(user, request)
            
            # For HTMX requests, return success message
            if request.headers.get('HX-Request'):
                return JsonResponse({
                    'success': True,
                    'message': 'Account created successfully! Please check your email to verify your account.',
                    'redirect': reverse('auth:login')
                })
            
            messages.success(request, 'Account created successfully! Please check your email to verify your account.')
            return redirect('auth:login')
        
        else:
            # For HTMX requests, return form errors
            if request.headers.get('HX-Request'):
                return render(request, 'auth/partials/register_form.html', {'form': form})
    
    else:
        form = UserRegistrationForm()
    
    # For HTMX requests, return just the form
    if request.headers.get('HX-Request'):
        return render(request, 'auth/partials/register_form.html', {'form': form})
    
    return render(request, 'auth/register.html', {'form': form})


def login_view(request):
    """User login view with HTMX support."""
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            
            # Update last login IP
            user.last_login_ip = get_client_ip(request)
            user.save(update_fields=['last_login_ip'])
            
            # For HTMX requests, return success response
            if request.headers.get('HX-Request'):
                redirect_url = request.GET.get('next', reverse('home'))
                return JsonResponse({
                    'success': True,
                    'message': f'Welcome back, {user.display_name}!',
                    'redirect': redirect_url
                })
            
            messages.success(request, f'Welcome back, {user.display_name}!')
            return redirect(request.GET.get('next', 'home'))
        
        else:
            # For HTMX requests, return form errors
            if request.headers.get('HX-Request'):
                return render(request, 'auth/partials/login_form.html', {'form': form})
    
    else:
        form = UserLoginForm()
    
    # For HTMX requests, return just the form
    if request.headers.get('HX-Request'):
        return render(request, 'auth/partials/login_form.html', {'form': form})
    
    return render(request, 'auth/login.html', {'form': form})


@login_required
def logout_view(request):
    """User logout view."""
    
    user_name = request.user.display_name
    logout(request)
    
    # For HTMX requests
    if request.headers.get('HX-Request'):
        return JsonResponse({
            'success': True,
            'message': f'Goodbye, {user_name}!',
            'redirect': reverse('home')
        })
    
    messages.success(request, f'Goodbye, {user_name}!')
    return redirect('home')


def password_reset_request_view(request):
    """Password reset request view."""
    
    if request.method == 'POST':
        form = PasswordResetRequestForm(request.POST)
        
        if form.is_valid():
            email = form.cleaned_data['email']
            user = User.objects.get(email=email)
            
            # Create password reset token
            token = PasswordResetToken.create_for_user(user)
            
            # Send reset email
            send_password_reset_email(user, token, request)
            
            # For HTMX requests
            if request.headers.get('HX-Request'):
                return JsonResponse({
                    'success': True,
                    'message': 'Password reset instructions have been sent to your email.',
                })
            
            messages.success(request, 'Password reset instructions have been sent to your email.')
            return redirect('auth:login')
        
        else:
            # For HTMX requests, return form errors
            if request.headers.get('HX-Request'):
                return render(request, 'auth/partials/password_reset_form.html', {'form': form})
    
    else:
        form = PasswordResetRequestForm()
    
    # For HTMX requests, return just the form
    if request.headers.get('HX-Request'):
        return render(request, 'auth/partials/password_reset_form.html', {'form': form})
    
    return render(request, 'auth/password_reset_request.html', {'form': form})


def password_reset_confirm_view(request, token):
    """Password reset confirmation view."""
    
    # Validate token
    reset_token = get_object_or_404(PasswordResetToken, token=token)
    
    if not reset_token.is_valid:
        messages.error(request, 'This password reset link has expired or is invalid.')
        return redirect('auth:password-reset-request')
    
    if request.method == 'POST':
        form = PasswordResetConfirmForm(request.POST)
        
        if form.is_valid():
            # Update user password
            user = reset_token.user
            user.set_password(form.cleaned_data['password1'])
            user.save()
            
            # Mark token as used
            reset_token.mark_as_used()
            
            # For HTMX requests
            if request.headers.get('HX-Request'):
                return JsonResponse({
                    'success': True,
                    'message': 'Your password has been reset successfully. You can now log in.',
                    'redirect': reverse('auth:login')
                })
            
            messages.success(request, 'Your password has been reset successfully. You can now log in.')
            return redirect('auth:login')
        
        else:
            # For HTMX requests, return form errors
            if request.headers.get('HX-Request'):
                return render(request, 'auth/partials/password_reset_confirm_form.html', {
                    'form': form, 'token': token
                })
    
    else:
        form = PasswordResetConfirmForm()
    
    # For HTMX requests, return just the form
    if request.headers.get('HX-Request'):
        return render(request, 'auth/partials/password_reset_confirm_form.html', {
            'form': form, 'token': token
        })
    
    return render(request, 'auth/password_reset_confirm.html', {
        'form': form, 'token': token
    })


def verify_email_view(request, token):
    """Email verification view."""
    
    try:
        user = User.objects.get(email_verification_token=token)
        
        if user.is_verification_token_valid():
            user.verify_email()
            messages.success(request, 'Your email has been verified successfully!')
            
            # Auto-login the user
            login(request, user)
            return redirect('home')
        
        else:
            messages.error(request, 'This verification link has expired.')
            return redirect('auth:resend-verification')
    
    except User.DoesNotExist:
        messages.error(request, 'Invalid verification link.')
        return redirect('auth:login')


@login_required
def resend_verification_view(request):
    """Resend email verification."""
    
    if request.user.email_verified:
        messages.info(request, 'Your email is already verified.')
        return redirect('home')
    
    if request.method == 'POST':
        # Generate new token and send email
        request.user.generate_verification_token()
        send_verification_email(request.user, request)
        
        if request.headers.get('HX-Request'):
            return JsonResponse({
                'success': True,
                'message': 'Verification email sent! Please check your inbox.',
            })
        
        messages.success(request, 'Verification email sent! Please check your inbox.')
        return redirect('home')
    
    return render(request, 'auth/resend_verification.html')


@login_required
def profile_view(request):
    """User profile view and update."""
    
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        
        if form.is_valid():
            form.save()
            
            if request.headers.get('HX-Request'):
                return JsonResponse({
                    'success': True,
                    'message': 'Profile updated successfully!',
                })
            
            messages.success(request, 'Profile updated successfully!')
            return redirect('auth:profile')
        
        else:
            # For HTMX requests, return form errors
            if request.headers.get('HX-Request'):
                return render(request, 'auth/partials/profile_form.html', {'form': form})
    
    else:
        form = ProfileUpdateForm(instance=request.user)
    
    return render(request, 'auth/profile.html', {'form': form})


# Helper functions

def get_client_ip(request):
    """Get client IP address from request."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def send_verification_email(user, request):
    """Send email verification email."""
    
    subject = 'Verify your UberPast account'
    verification_url = request.build_absolute_uri(
        reverse('auth:verify-email', kwargs={'token': user.email_verification_token})
    )
    
    html_message = render_to_string('auth/emails/verification_email.html', {
        'user': user,
        'verification_url': verification_url,
    })
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        html_message=html_message,
    )


def send_password_reset_email(user, token, request):
    """Send password reset email."""
    
    subject = 'Reset your UberPast password'
    reset_url = request.build_absolute_uri(
        reverse('auth:password-reset-confirm', kwargs={'token': token.token})
    )
    
    html_message = render_to_string('auth/emails/password_reset_email.html', {
        'user': user,
        'reset_url': reset_url,
    })
    plain_message = strip_tags(html_message)
    
    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        html_message=html_message,
    )
