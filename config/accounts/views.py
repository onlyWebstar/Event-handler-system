

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from .models import User, HostProfile, AttendeeProfile
from django.utils import timezone
from .utils import send_verification_email, send_password_reset_email, send_welcome_email
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.forms import SetPasswordForm


def register(request):
    """
    Registration choice page
    """
    return render(request, 'accounts/register_choice.html')


def register_attendee(request):
    """
    Attendee registration
    """
    if request.method == 'POST':
        # Get form data
        email = request.POST.get('email')
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        # Validation
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/register_attendee.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'accounts/register_attendee.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'accounts/register_attendee.html')
        
        try:
            # Create user
            user = User.objects.create_user(
                email=email,
                username=username,
                first_name=first_name,
                last_name=last_name,
                password=password,
                role=User.UserRole.ATTENDEE,
                is_active=False  # Account inactive until verified
            )
            
            # Create attendee profile
            AttendeeProfile.objects.create(user=user)

            # Send verification email
            send_verification_email(user, request)
            
            messages.success(request, 'Registration successful! Please check your email to verify your account.')
            return redirect('accounts:login')
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return render(request, 'accounts/register_attendee.html')
    
    return render(request, 'accounts/register_attendee.html')


def register_host(request):
    """
    Host registration with email verification
    """
    if request.method == 'POST':
        # Get form data
        email = request.POST.get('email')
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        organization_name = request.POST.get('organization_name')
        organization_type = request.POST.get('organization_type')
        
        # Validation
        if password != password_confirm:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'accounts/register_host.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'accounts/register_host.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'accounts/register_host.html')
        
        try:
            # Create user
            user = User.objects.create_user(
                email=email,
                username=username,
                first_name=first_name,
                last_name=last_name,
                password=password,
                role=User.UserRole.HOST,
                is_active=False  # Account inactive until verified
            )
            
            # Create host profile
            HostProfile.objects.create(
                user=user,
                organization_name=organization_name,
                organization_type=organization_type
            )

            # Send verification email
            send_verification_email(user, request)
            
            messages.success(request, 'Registration successful! Please check your email to verify your account.')
            return redirect('accounts:login')
        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return render(request, 'accounts/register_host.html')
    
    return render(request, 'accounts/register_host.html')

def verify_email(request, token):
    """Email verification"""
    try:
        user = User.objects.get(email_verification_token=token)
        
        if user.is_email_verified:
            messages.info(request, 'Email already verified. You can login now.')
            return redirect('accounts:login')
        
        # Verify email and activate account
        user.is_email_verified = True
        user.is_active = True  # Activate account
        user.email_verification_token = ''  # Clear token
        user.save()
        
        # Send welcome email
        try:
            send_welcome_email(user)
        except:
            pass  # Don't fail if welcome email fails
        
        messages.success(
            request,
            'Email verified successfully! Your account is now active. Please login.'
        )
        return redirect('accounts:login')
        
    except User.DoesNotExist:
        messages.error(request, 'Invalid or expired verification link.')
        return redirect('accounts:login')


@login_required
def resend_verification(request):
    """Resend verification email"""
    user = request.user
    
    if user.is_email_verified:
        messages.info(request, 'Your email is already verified.')
        return redirect('accounts:dashboard')
    
    try:
        send_verification_email(user, request)
        messages.success(request, 'Verification email sent! Please check your inbox.')
    except Exception as e:
        messages.error(request, f'Failed to send email: {str(e)}')
    
    return redirect('accounts:profile')



def user_login(request):
    """
    User login with email verification check
    """
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    
    if request.method == 'POST':
        email_or_username = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        # Try to find user
        user_obj = None
        try:
            if '@' in email_or_username:
                user_obj = User.objects.get(email=email_or_username)
            else:
                user_obj = User.objects.get(username=email_or_username)
        except User.DoesNotExist:
            messages.error(request, 'Invalid email or password.')
            return render(request, 'accounts/login.html')
        
        # Check if email is verified
        if not user_obj.is_email_verified:
            messages.warning(
                request,
                'Please verify your email address before logging in. '
                'Check your inbox for the verification link.'
            )
            # Optionally provide resend link
            context = {
                'show_resend': True,
                'user_email': user_obj.email
            }
            return render(request, 'accounts/login.html', context)
        
        # Check password
        if user_obj.check_password(password):
            # Authenticate
            user = authenticate(request, username=user_obj.username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name}!')
                next_url = request.GET.get('next', 'accounts:dashboard')
                return redirect(next_url)
        
        messages.error(request, 'Invalid email or password.')
    
    return render(request, 'accounts/login.html')





@login_required
def user_logout(request):
    """
    User logout
    """
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('events:home')


@login_required
def dashboard(request):
    """
    Direct users to their specific dashboard based on role
    """
    if request.user.role == 'HOST':
        # Get events created by this host
        from events.models import Event
        events = Event.objects.filter(host=request.user).order_by('-created_at')[:5]
        
        # Calculate total events
        total_events = Event.objects.filter(host=request.user).count()
        
        context = {
            'events': events,
            'total_events': total_events,
        }
        return render(request, 'accounts/host_dashboard.html', context)
    else:
        # Get tickets for attendee
        from tickets.models import Ticket
        tickets = Ticket.objects.filter(
            user=request.user
        ).select_related('event', 'ticket_type').order_by('-created_at')[:5]
        
        # Count upcoming events
        from django.utils import timezone
        upcoming_events = Ticket.objects.filter(
            user=request.user,
            event__start_datetime__gt=timezone.now()
        ).values('event').distinct().count()
        
        context = {
            'tickets': tickets,
            'upcoming_events': upcoming_events,
        }
        return render(request, 'accounts/attendee_dashboard.html', context)
@login_required
def profile(request):
    """
    User profile view
    """
    return render(request, 'accounts/profile.html', {'user': request.user})


@login_required
def edit_profile(request):
    """
    Edit user profile
    """
    if request.method == 'POST':
        user = request.user
        
        # Update user fields
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        user.bio = request.POST.get('bio', user.bio)
        user.city = request.POST.get('city', user.city)
        user.country = request.POST.get('country', user.country)
        
        # Handle profile picture
        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']
        
        user.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('accounts:profile')
    
    return render(request, 'accounts/edit_profile.html')


def public_profile(request, username):
    """
    Public profile view
    """
    from django.shortcuts import get_object_or_404
    user = get_object_or_404(User, username=username)
    
    context = {'profile_user': user}
    
    if user.is_host:
        from events.models import Event
        events = Event.objects.filter(host=user, status='PUBLISHED').order_by('-start_datetime')
        context['events'] = events
    
    return render(request, 'accounts/public_profile.html', context)


def password_reset_request(request):
    """Password reset request"""
    if request.method == 'POST':
        email = request.POST.get('email')
        
        try:
            user = User.objects.get(email=email)
            
            # Send password reset email
            send_password_reset_email(user, request)
            
            messages.success(
                request, 
                'Password reset link has been sent to your email. Please check your inbox.'
            )
            return redirect('accounts:login')
        except User.DoesNotExist:
            # Don't reveal if email exists or not (security)
            messages.success(
                request,
                'If an account exists with that email, '
                'a password reset link has been sent.'
            )
            return redirect('accounts:login')
    
    return render(request, 'accounts/password_reset.html')


        
def password_reset_confirm(request, uidb64, token):
    """Password reset confirmation"""
    try:
        # Decode user ID
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
        
        # Verify token
        if not default_token_generator.check_token(user, token):
            messages.error(request, 'Invalid or expired password reset link.')
            return redirect('accounts:password_reset')
        
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(
                    request,
                    'Password reset successful! You can now login with your new password.'
                )
                return redirect('accounts:login')
        else:
            form = SetPasswordForm(user)
        
        return render(request, 'accounts/password_reset_confirm.html', {
            'form': form,
            'validlink': True,
            'uidb64': uidb64,
            'token': token
        })
        
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        messages.error(request, 'Invalid password reset link.')
        return redirect('accounts:password_reset')
