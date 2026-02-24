from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
import secrets


def generate_verification_token():
    """Generate a secure random token for email verification"""
    return secrets.token_urlsafe(32)


def send_verification_email(user, request):
    """Send email verification link to user"""
    # Generate verification token
    token = generate_verification_token()
    user.email_verification_token = token
    user.save()
    
    # Build verification URL
    verification_url = request.build_absolute_uri(
        f'/accounts/verify-email/{token}/'
    )
    
    # Email context
    context = {
        'user': user,
        'verification_url': verification_url,
        'site_name': settings.SITE_NAME,
    }
    
    # Render email templates
    html_message = render_to_string('accounts/emails/verification_email.html', context)
    plain_message = strip_tags(html_message)
    
    # Send email
    send_mail(
        subject=f'Verify your {settings.SITE_NAME} account',
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )


def send_password_reset_email(user, request):
    """Send password reset link to user"""
    # Generate token using Django's built-in token generator
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    
    # Build reset URL
    reset_url = request.build_absolute_uri(
        f'/accounts/password-reset/{uid}/{token}/'
    )
    
    # Email context
    context = {
        'user': user,
        'reset_url': reset_url,
        'site_name': settings.SITE_NAME,
    }
    
    # Render email templates
    html_message = render_to_string('accounts/emails/password_reset_email.html', context)
    plain_message = strip_tags(html_message)
    
    # Send email
    send_mail(
        subject=f'Reset your {settings.SITE_NAME} password',
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )


def send_welcome_email(user):
    """Send welcome email after successful verification"""
    context = {
        'user': user,
        'site_name': settings.SITE_NAME,
        'login_url': f'{settings.SITE_URL}/accounts/login/',
    }
    
    # Render email templates
    html_message = render_to_string('accounts/emails/welcome_email.html', context)
    plain_message = strip_tags(html_message)
    
    # Send email
    send_mail(
        subject=f'Welcome to {settings.SITE_NAME}!',
        message=plain_message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        html_message=html_message,
        fail_silently=False,
    )