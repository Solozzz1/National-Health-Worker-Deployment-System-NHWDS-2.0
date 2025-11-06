from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Q, Avg
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.paginator import Paginator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
import csv
import logging
from datetime import datetime, timedelta

from .models import (
    HealthWorker, Facility, Vacancy, Posting,
    Incentive, AuditTrail, UserProfile
)
from .forms import (
    UserRegistrationForm, HealthWorkerForm, FacilityForm,
    VacancyForm, PostingForm, PostingReviewForm, IncentiveForm
)
from .utils.matching_engine import run_auto_matching, MatchingEngine
from .utils.audit_logger import log_action, get_user_ip, AuditMixin
from .utils.reports import ReportGenerator
from .decorators import role_required, admin_required, hr_or_admin_required
from .utils.constants import PROVINCES

logger = logging.getLogger(__name__)

# Simple auth state endpoint for tests
@login_required
def whoami(request):
    profile = getattr(request.user, 'profile', None)
    return JsonResponse({
        'authenticated': True,
        'username': request.user.username,
        'role': profile.role if profile else None,
    })

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def apply_user_data_filters(queryset, user, model_type='facility'):
    """
    Apply province/district-level filtering based on user role.
    
    Args:
        queryset: Django QuerySet to filter
        user: User object
        model_type: Type of model ('facility', 'worker', 'posting', 'vacancy')
    
    Returns:
        Filtered queryset based on user's role and jurisdiction
    """
    try:
        profile = user.profile
        role = profile.role
        
        # Admins and Viewers see everything
        if role in ['ADMIN', 'VIEWER'] or user.is_superuser:
            return queryset
        
        # HR Officers see their province/district
        if role == 'HR_OFFICER':
            if profile.province:
                if model_type == 'facility':
                    queryset = queryset.filter(province=profile.province)
                elif model_type == 'worker':
                    queryset = queryset.filter(province=profile.province)
                elif model_type == 'posting':
                    queryset = queryset.filter(facility__province=profile.province)
                elif model_type == 'vacancy':
                    queryset = queryset.filter(facility__province=profile.province)
                
                # Further filter by district if specified
                if profile.district:
                    if model_type == 'facility':
                        queryset = queryset.filter(district=profile.district)
                    elif model_type == 'worker':
                        queryset = queryset.filter(district=profile.district)
                    elif model_type in ['posting', 'vacancy']:
                        queryset = queryset.filter(facility__district=profile.district)
        
        # Facility Managers see their province
        elif role == 'FACILITY_MANAGER':
            if profile.province:
                if model_type == 'facility':
                    queryset = queryset.filter(province=profile.province)
                elif model_type == 'worker':
                    queryset = queryset.filter(province=profile.province)
                elif model_type == 'posting':
                    queryset = queryset.filter(facility__province=profile.province)
                elif model_type == 'vacancy':
                    queryset = queryset.filter(facility__province=profile.province)
        
        return queryset
    
    except AttributeError:
        # User has no profile, return original queryset
        return queryset


def user_can_view_object(user, obj, model_type='facility'):
    try:
        profile = user.profile
        role = profile.role
        if role in ['ADMIN', 'VIEWER'] or user.is_superuser:
            return True
        province = getattr(obj, 'province', None)
        district = getattr(obj, 'district', None)
        if model_type in ['posting', 'vacancy']:
            facility = getattr(obj, 'facility', None)
            if facility is not None:
                province = getattr(facility, 'province', None)
                district = getattr(facility, 'district', None)
        if role == 'HR_OFFICER':
            if profile.province and province != profile.province:
                return False
            if profile.district and district and district != profile.district:
                return False
            return True
        if role == 'FACILITY_MANAGER':
            if profile.province and province != profile.province:
                return False
            return True
        return True
    except AttributeError:
        return True


# ============================================================================
# AUTHENTICATION VIEWS
# ============================================================================

def landing_page(request):
    """Landing page for the NHWDS system."""
    logger.info("="*60)
    logger.info("LANDING PAGE VIEW CALLED")
    logger.info(f"Request path: {request.path}")
    logger.info(f"Request method: {request.method}")
    logger.info(f"User: {request.user}")
    logger.info(f"Template to render: nhwds/landing.html")
    logger.info("="*60)
    return render(request, 'nhwds/landing.html')


def login_view(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            ip = get_user_ip(request)
            log_action(user, 'LOGIN', f'User {username}', 'User logged in', ip)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'nhwds/auth/login.html')


@login_required
def logout_view(request):
    """User logout view."""
    ip = get_user_ip(request)
    log_action(request.user, 'LOGOUT', f'User {request.user.username}', 'User logged out', ip)
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


def password_reset_request(request):
    """Password reset request view."""
    if request.method == 'POST':
        email = request.POST.get('email')

        # Find users with this email
        users = User.objects.filter(email=email)

        if users.exists():
            for user in users:
                # Generate password reset token
                token = default_token_generator.make_token(user)
                uid = urlsafe_base64_encode(force_bytes(user.pk))

                # Build reset URL
                reset_url = request.build_absolute_uri(
                    f'/password-reset-confirm/{uid}/{token}/'
                )

                # Send email
                subject = 'NHWDS - Password Reset Request'
                message = render_to_string('nhwds/auth/password_reset_email.html', {
                    'user': user,
                    'reset_url': reset_url,
                    'site_name': 'NHWDS',
                })

                try:
                    send_mail(
                        subject=subject,
                        message=message,
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[user.email],
                        html_message=message,
                        fail_silently=False,
                    )
                except Exception as e:
                    logger.error(f"Failed to send password reset email: {e}")

            messages.success(
                request,
                'If an account exists with that email, password reset instructions have been sent.'
            )
            return redirect('login')
        else:
            # Don't reveal if email exists or not (security best practice)
            messages.success(
                request,
                'If an account exists with that email, password reset instructions have been sent.'
            )
            return redirect('login')

    return render(request, 'nhwds/auth/password_reset_request.html')


def password_reset_confirm(request, uidb64, token):
    """Password reset confirmation view."""
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                ip = get_user_ip(request)
                log_action(user, 'UPDATE', f'User {user.username}', 'Password reset successfully', ip)
                messages.success(request, 'Your password has been reset successfully. You can now login.')
                return redirect('login')
        else:
            form = SetPasswordForm(user)

        return render(request, 'nhwds/auth/password_reset_confirm.html', {'form': form})
    else:
        messages.error(request, 'The password reset link is invalid or has expired.')
        return redirect('password_reset_request')


@login_required
def change_password(request):
    """Change password view for logged-in users."""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep user logged in
            ip = get_user_ip(request)
            log_action(user, 'UPDATE', f'User {user.username}', 'Password changed', ip)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('user_profile')
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'nhwds/auth/change_password.html', {'form': form})


@login_required
def user_profile(request):
    """User profile view and update."""
    profile = request.user.profile

    if request.method == 'POST':
        # Update user information
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.save()

        # Update profile information
        profile.phone_number = request.POST.get('phone_number', '')
        profile.save()

        ip = get_user_ip(request)
        log_action(request.user, 'UPDATE', f'User {request.user.username}', 'Profile updated', ip)
        messages.success(request, 'Your profile has been updated successfully!')
        return redirect('user_profile')

    return render(request, 'nhwds/auth/user_profile.html', {'profile': profile})


@admin_required
def register_view(request):
    """User registration view (for admin use only)."""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            ip = get_user_ip(request)
            log_action(request.user, 'CREATE', f'User {user.username}', f'Created user account', ip)
            messages.success(request, f'Account created successfully for {user.username}!')
            return redirect('user_management')
    else:
        form = UserRegistrationForm()

    return render(request, 'nhwds/auth/register.html', {'form': form})


@admin_required
def user_management(request):
    """User management dashboard for admins and HR officers."""
    users = User.objects.all().select_related('profile').order_by('-date_joined')

    # Filtering
    role_filter = request.GET.get('role')
    search_query = request.GET.get('search')
    status_filter = request.GET.get('status')
    province_filter = request.GET.get('province')

    if role_filter:
        users = users.filter(profile__role=role_filter)
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    if status_filter:
        if status_filter == 'active':
            users = users.filter(is_active=True)
        elif status_filter == 'inactive':
            users = users.filter(is_active=False)
    if province_filter:
        users = users.filter(profile__province=province_filter)

    # Pagination
    paginator = Paginator(users, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Statistics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    admin_count = UserProfile.objects.filter(role='ADMIN').count()

    # Recent logins (last 24 hours)
    twenty_four_hours_ago = timezone.now() - timedelta(hours=24)
    recent_logins = User.objects.filter(
        last_login__gte=twenty_four_hours_ago
    ).count()

    # Standard province list for filter
    provinces = PROVINCES

    # Additional statistics for counts
    critical_count = Vacancy.objects.filter(status='OPEN', priority='CRITICAL').count() if hasattr(Vacancy, 'priority') else 0
    filled_count = Vacancy.objects.filter(status='FILLED').count()

    context = {
        'page_obj': page_obj,
        'role_choices': UserProfile.ROLE_CHOICES,
        'total_users': total_users,
        'active_users': active_users,
        'admin_count': admin_count,
        'recent_logins': recent_logins,
        'provinces': provinces,
        'critical_count': critical_count,
        'filled_count': filled_count,
    }

    return render(request, 'nhwds/admin/user_management.html', context)


@admin_required
def user_edit(request, user_id):
    """Edit user account and profile."""
    user = get_object_or_404(User, id=user_id)
    profile = user.profile

    if request.method == 'POST':
        # Update user basic info
        user.username = request.POST.get('username', user.username)
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.is_active = request.POST.get('is_active') == 'on'
        user.save()

        # Update profile
        profile.role = request.POST.get('role', profile.role)
        profile.province = request.POST.get('province', '')
        profile.district = request.POST.get('district', '')
        profile.phone_number = request.POST.get('phone_number', '')
        profile.save()

        ip = get_user_ip(request)
        log_action(request.user, 'UPDATE', f'User {user.username}',
                  f'Admin updated user account', ip)
        messages.success(request, f'User {user.username} updated successfully!')
        return redirect('user_management')

    context = {
        'edit_user': user,
        'edit_profile': profile,
        'role_choices': UserProfile.ROLE_CHOICES,
        'provinces': PROVINCES,
    }

    return render(request, 'nhwds/admin/user_edit.html', context)


@admin_required
def user_delete(request, user_id):
    """Delete user account (admin only)."""
    user = get_object_or_404(User, id=user_id)

    # Prevent self-deletion
    if user == request.user:
        messages.error(request, 'You cannot delete your own account!')
        return redirect('user_management')

    if request.method == 'POST':
        username = user.username
        ip = get_user_ip(request)
        log_action(request.user, 'DELETE', f'User {username}',
                  f'Admin deleted user account', ip)
        user.delete()
        messages.success(request, f'User {username} has been deleted.')
        return redirect('user_management')

    return render(request, 'nhwds/admin/user_delete_confirm.html', {'delete_user': user})


@admin_required
def user_reset_password(request, user_id):
    """Admin reset user password."""
    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        form = SetPasswordForm(user, request.POST)
        if form.is_valid():
            form.save()
            ip = get_user_ip(request)
            log_action(request.user, 'UPDATE', f'User {user.username}',
                      f'Admin reset user password', ip)
            messages.success(request, f'Password reset successfully for {user.username}!')
            return redirect('user_management')
    else:
        form = SetPasswordForm(user)

    return render(request, 'nhwds/admin/user_reset_password.html', {
        'form': form,
        'reset_user': user
    })


@admin_required
def user_bulk_actions(request):
    """Handle bulk user actions like activate/deactivate multiple users."""
    if request.method == 'POST':
        action = request.POST.get('action')
        user_ids = request.POST.getlist('user_ids')
        
        if not user_ids:
            messages.warning(request, 'No users selected for bulk action.')
            return redirect('user_management')
        
        users = User.objects.filter(id__in=user_ids)
        ip = get_user_ip(request)
        
        if action == 'activate':
            users.update(is_active=True)
            log_action(request.user, 'BULK_UPDATE', f'{users.count()} Users', 
                      f'Bulk activated {users.count()} users', ip)
            messages.success(request, f'Successfully activated {users.count()} users.')
            
        elif action == 'deactivate':
            users.update(is_active=False)
            log_action(request.user, 'BULK_UPDATE', f'{users.count()} Users', 
                      f'Bulk deactivated {users.count()} users', ip)
            messages.success(request, f'Successfully deactivated {users.count()} users.')
            
        elif action == 'delete':
            # Prevent self-deletion
            users = users.exclude(id=request.user.id)
            count = users.count()
            users.delete()
            log_action(request.user, 'BULK_DELETE', f'{count} Users', 
                      f'Bulk deleted {count} users', ip)
            messages.success(request, f'Successfully deleted {count} users.')
            
        elif action == 'change_role':
            new_role = request.POST.get('new_role')
            if new_role in [choice[0] for choice in UserProfile.ROLE_CHOICES]:
                for user in users:
                    if hasattr(user, 'profile'):
                        user.profile.role = new_role
                        user.profile.save()
                log_action(request.user, 'BULK_UPDATE', f'{users.count()} Users', 
                          f'Bulk changed role to {new_role} for {users.count()} users', ip)
                messages.success(request, f'Successfully changed role to {new_role} for {users.count()} users.')
            else:
                messages.error(request, 'Invalid role selected.')
    
    return redirect('user_management')


@admin_required
def user_export_csv(request):
    """Export users to CSV file."""
    users = User.objects.all().select_related('profile')
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="nhwds_users.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Username', 'Email', 'First Name', 'Last Name', 'Role', 
        'Province', 'District', 'Phone', 'Active', 'Date Joined', 'Last Login'
    ])
    
    for user in users:
        profile = getattr(user, 'profile', None)
        writer.writerow([
            user.username,
            user.email,
            user.first_name,
            user.last_name,
            profile.role if profile else 'No Role',
            profile.province if profile else '',
            profile.district if profile else '',
            profile.phone_number if profile else '',
            'Yes' if user.is_active else 'No',
            user.date_joined.strftime('%Y-%m-%d %H:%M:%S'),
            user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else 'Never'
        ])
    
    ip = get_user_ip(request)
    log_action(request.user, 'EXPORT', 'Users CSV', 'Exported users to CSV', ip)
    
    return response


@admin_required
def user_import_csv(request):
    """Import users from CSV file."""
    if request.method == 'POST':
        csv_file = request.FILES.get('csv_file')
        if not csv_file:
            messages.error(request, 'No CSV file provided.')
            return redirect('user_management')
        
        try:
            import io
            import csv as csv_module
            
            # Read CSV file
            file_data = csv_file.read().decode('utf-8')
            csv_data = csv_module.DictReader(io.StringIO(file_data))
            
            created_count = 0
            error_count = 0
            errors = []
            
            for row in csv_data:
                try:
                    # Create user
                    user = User.objects.create_user(
                        username=row['Username'],
                        email=row['Email'],
                        first_name=row.get('First Name', ''),
                        last_name=row.get('Last Name', ''),
                        password='temp_password_123'  # Default password
                    )
                    
                    # Create profile
                    prov_raw = (row.get('Province', '') or '').strip()
                    province = prov_raw
                    if prov_raw:
                        for p in PROVINCES:
                            if p.lower() == prov_raw.lower():
                                province = p
                                break
                        else:
                            province = ''
                    UserProfile.objects.create(
                        user=user,
                        role=row.get('Role', 'VIEWER'),
                        province=province,
                        district=row.get('District', ''),
                        phone_number=row.get('Phone', '')
                    )
                    
                    created_count += 1
                    
                except Exception as e:
                    error_count += 1
                    errors.append(f"Row {row.get('Username', 'Unknown')}: {str(e)}")
            
            ip = get_user_ip(request)
            log_action(request.user, 'IMPORT', 'Users CSV', 
                      f'Imported {created_count} users from CSV', ip)
            
            if created_count > 0:
                messages.success(request, f'Successfully imported {created_count} users.')
            if error_count > 0:
                messages.warning(request, f'{error_count} users failed to import. Check logs for details.')
                for error in errors[:5]:  # Show first 5 errors
                    messages.error(request, error)
            
        except Exception as e:
            messages.error(request, f'Error processing CSV file: {str(e)}')
    
    return redirect('user_management')


# ============================================================================
# DASHBOARD & ANALYTICS
# ============================================================================

@login_required
def dashboard(request):
    """Main dashboard - routes to role-specific dashboards."""
    # Get user profile
    try:
        profile = request.user.profile
        role = profile.role
    except:
        profile = None
        role = None

    # Route to role-specific dashboard
    if role == 'FACILITY_MANAGER':
        return facility_manager_dashboard(request)
    elif role == 'VIEWER':
        # Viewers get read-only analytics
        return analytics_dashboard(request)
    else:
        # ADMIN and HR_OFFICER get full dashboard
        return admin_hr_dashboard(request)


def admin_hr_dashboard(request):
    """Full dashboard for Admin and HR Officer roles."""
    # Get user profile
    try:
        profile = request.user.profile
    except:
        profile = None

    # Calculate key metrics
    total_workers = HealthWorker.objects.count()
    total_facilities = Facility.objects.count()
    total_vacancies = Vacancy.objects.filter(status='OPEN').count()
    pending_postings = Posting.objects.filter(status='REQUESTED').count()

    # Workers by status
    workers_by_status = HealthWorker.objects.values('status').annotate(count=Count('status'))

    # Vacancies by province
    vacancies_by_province = Vacancy.objects.filter(status='OPEN').values(
        'facility__province'
    ).annotate(count=Count('vacancy_id'))

    # Recent postings
    recent_postings = Posting.objects.select_related(
        'worker', 'facility'
    ).order_by('-date_posted')[:5]

    # Fill rate calculation
    facilities_with_capacity = Facility.objects.exclude(total_staff_capacity=0)
    avg_fill_rate = 0
    if facilities_with_capacity.exists():
        total_capacity = sum([f.total_staff_capacity for f in facilities_with_capacity])
        total_current = sum([f.current_staff_count for f in facilities_with_capacity])
        avg_fill_rate = (total_current / total_capacity * 100) if total_capacity > 0 else 0

    # Hard-to-reach facilities (high hardship index)
    hard_to_reach = Facility.objects.filter(hardship_index__gte=7.0).count()

    context = {
        'profile': profile,
        'total_workers': total_workers,
        'total_facilities': total_facilities,
        'total_vacancies': total_vacancies,
        'pending_postings': pending_postings,
        'workers_by_status': workers_by_status,
        'vacancies_by_province': vacancies_by_province,
        'recent_postings': recent_postings,
        'avg_fill_rate': round(avg_fill_rate, 2),
        'hard_to_reach': hard_to_reach,
    }

    return render(request, 'nhwds/dashboard.html', context)


@login_required
def analytics_dashboard(request):
    """Detailed analytics dashboard with Chart.js visualizations."""
    # Province-wise distribution using canonical provinces
    provinces = PROVINCES
    province_data = []
    
    for province in provinces:
        facilities_count = Facility.objects.filter(province=province).count()
        workers_count = HealthWorker.objects.filter(province=province).count()
        vacancies_count = Vacancy.objects.filter(
            facility__province=province, status='OPEN'
        ).count()
        
        province_data.append({
            'province': province,
            'facilities': facilities_count,
            'workers': workers_count,
            'vacancies': vacancies_count
        })
    
    # Qualification distribution
    qualifications = HealthWorker.objects.values('qualification').annotate(
        count=Count('qualification')
    ).order_by('-count')
    
    # Monthly posting trends (last 6 months)
    six_months_ago = timezone.now() - timedelta(days=180)
    monthly_postings = Posting.objects.filter(
        date_posted__gte=six_months_ago
    ).extra(
        select={'month': 'EXTRACT(month FROM date_posted)'}
    ).values('month').annotate(count=Count('posting_id'))
    
    # Facility types distribution
    facility_types = Facility.objects.values('facility_type').annotate(
        count=Count('facility_id')
    ).order_by('-count')
    
    # Hardship analysis
    hardship_ranges = [
        {'label': 'Low (0-3)', 'min': 0, 'max': 3},
        {'label': 'Medium (3-6)', 'min': 3, 'max': 6},
        {'label': 'High (6-10)', 'min': 6, 'max': 10},
    ]
    
    hardship_data = []
    for hr in hardship_ranges:
        count = Facility.objects.filter(
            hardship_index__gte=hr['min'], 
            hardship_index__lt=hr['max']
        ).count()
        hardship_data.append({'label': hr['label'], 'count': count})
    
    context = {
        'province_data': province_data,
        'qualifications': qualifications,
        'monthly_postings': monthly_postings,
        'facility_types': facility_types,
        'hardship_data': hardship_data,
    }
    
    return render(request, 'nhwds/analytics.html', context)


# ============================================================================
# HEALTH WORKER MANAGEMENT (DEPLOYMENT REGISTRY)
# ============================================================================

@login_required
def worker_list(request):
    """List all health workers with filtering."""
    workers = HealthWorker.objects.all().select_related('current_facility')
    
    # Apply role-based data filtering
    workers = apply_user_data_filters(workers, request.user, 'worker')
    
    # Filtering
    status_filter = request.GET.get('status')
    qualification_filter = request.GET.get('qualification')
    province_filter = request.GET.get('province')
    search_query = request.GET.get('search')
    
    if status_filter:
        workers = workers.filter(status=status_filter)
    if qualification_filter:
        workers = workers.filter(qualification=qualification_filter)
    if province_filter:
        workers = workers.filter(province=province_filter)
    if search_query:
        workers = workers.filter(
            Q(name__icontains=search_query) | 
            Q(worker_id__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(workers, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    provinces = PROVINCES
    
    context = {
        'page_obj': page_obj,
        'provinces': provinces,
        'status_choices': HealthWorker.STATUS_CHOICES,
        'qualification_choices': HealthWorker.QUALIFICATION_CHOICES,
    }
    
    return render(request, 'nhwds/workers/list.html', context)


@login_required
def worker_detail(request, worker_id):
    """View details of a specific health worker."""
    worker = get_object_or_404(HealthWorker, worker_id=worker_id)
    if not user_can_view_object(request.user, worker, 'worker'):
        messages.error(request, 'You do not have permission to view this worker.')
        return redirect('dashboard')
    postings = worker.postings.all().order_by('-date_posted')[:10]
    incentives = worker.incentives.all().order_by('-date_applied')
    
    context = {
        'worker': worker,
        'postings': postings,
        'incentives': incentives,
    }
    
    return render(request, 'nhwds/workers/detail.html', context)


@login_required
@hr_or_admin_required
def worker_create(request):
    """Create a new health worker record."""
    if request.method == 'POST':
        form = HealthWorkerForm(request.POST)
        if form.is_valid():
            worker = form.save()
            ip = get_user_ip(request)
            log_action(request.user, 'CREATE', f'HealthWorker: {worker.worker_id}', 
                      f'Created worker: {worker.name}', ip)
            messages.success(request, f'Health worker {worker.name} created successfully!')
            return redirect('worker_detail', worker_id=worker.worker_id)
    else:
        form = HealthWorkerForm()
    
    return render(request, 'nhwds/workers/form.html', {'form': form, 'action': 'Create'})


@login_required
@hr_or_admin_required
def worker_update(request, worker_id):
    """Update an existing health worker record."""
    worker = get_object_or_404(HealthWorker, worker_id=worker_id)
    
    if request.method == 'POST':
        form = HealthWorkerForm(request.POST, instance=worker)
        if form.is_valid():
            worker = form.save()
            ip = get_user_ip(request)
            log_action(request.user, 'UPDATE', f'HealthWorker: {worker.worker_id}', 
                      f'Updated worker: {worker.name}', ip)
            messages.success(request, f'Health worker {worker.name} updated successfully!')
            return redirect('worker_detail', worker_id=worker.worker_id)
    else:
        form = HealthWorkerForm(instance=worker)
    
    return render(request, 'nhwds/workers/form.html', {
        'form': form, 
        'action': 'Update',
        'worker': worker
    })


@login_required
@admin_required
def worker_delete(request, worker_id):
    """Delete a health worker record (admin only)."""
    worker = get_object_or_404(HealthWorker, worker_id=worker_id)
    
    if request.method == 'POST':
        worker_name = worker.name
        ip = get_user_ip(request)
        log_action(request.user, 'DELETE', f'HealthWorker: {worker.worker_id}', 
                  f'Deleted worker: {worker_name}', ip)
        worker.delete()
        messages.success(request, f'Health worker {worker_name} deleted successfully!')
        return redirect('worker_list')
    
    return render(request, 'nhwds/workers/delete_confirm.html', {'worker': worker})


# ============================================================================
# FACILITY MANAGEMENT
# ============================================================================

@login_required
def facility_list(request):
    """List all health facilities with filtering."""
    facilities = Facility.objects.all()
    
    # Apply role-based data filtering
    facilities = apply_user_data_filters(facilities, request.user, 'facility')
    
    # Filtering
    facility_type_filter = request.GET.get('facility_type')
    province_filter = request.GET.get('province')
    search_query = request.GET.get('search')
    
    if facility_type_filter:
        facilities = facilities.filter(facility_type=facility_type_filter)
    if province_filter:
        facilities = facilities.filter(province=province_filter)
    if search_query:
        facilities = facilities.filter(
            Q(name__icontains=search_query) | 
            Q(facility_id__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(facilities, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    provinces = PROVINCES
    
    context = {
        'page_obj': page_obj,
        'provinces': provinces,
        'facility_type_choices': Facility.FACILITY_TYPES,
    }
    
    return render(request, 'nhwds/facilities/list.html', context)


@login_required
def facility_detail(request, facility_id):
    """View details of a specific facility."""
    facility = get_object_or_404(Facility, facility_id=facility_id)
    if not user_can_view_object(request.user, facility, 'facility'):
        messages.error(request, 'You do not have permission to view this facility.')
        return redirect('dashboard')
    staff = facility.current_staff.all()
    vacancies = facility.vacancies.filter(status='OPEN')
    recent_postings = facility.postings.all().order_by('-date_posted')[:10]
    
    context = {
        'facility': facility,
        'staff': staff,
        'vacancies': vacancies,
        'recent_postings': recent_postings,
    }
    
    return render(request, 'nhwds/facilities/detail.html', context)


@login_required
@hr_or_admin_required
def facility_create(request):
    """Create a new facility record."""
    if request.method == 'POST':
        form = FacilityForm(request.POST)
        if form.is_valid():
            facility = form.save()
            ip = get_user_ip(request)
            log_action(request.user, 'CREATE', f'Facility: {facility.facility_id}', 
                      f'Created facility: {facility.name}', ip)
            messages.success(request, f'Facility {facility.name} created successfully!')
            return redirect('facility_detail', facility_id=facility.facility_id)
    else:
        form = FacilityForm()
    
    return render(request, 'nhwds/facilities/form.html', {'form': form, 'action': 'Create'})


@login_required
@hr_or_admin_required
def facility_update(request, facility_id):
    """Update an existing facility record."""
    facility = get_object_or_404(Facility, facility_id=facility_id)
    
    if request.method == 'POST':
        form = FacilityForm(request.POST, instance=facility)
        if form.is_valid():
            facility = form.save()
            ip = get_user_ip(request)
            log_action(request.user, 'UPDATE', f'Facility: {facility.facility_id}', 
                      f'Updated facility: {facility.name}', ip)
            messages.success(request, f'Facility {facility.name} updated successfully!')
            return redirect('facility_detail', facility_id=facility.facility_id)
    else:
        form = FacilityForm(instance=facility)
    
    return render(request, 'nhwds/facilities/form.html', {
        'form': form, 
        'action': 'Update',
        'facility': facility
    })


# ============================================================================
# VACANCY MANAGEMENT
# ============================================================================

@login_required
def vacancy_list(request):
    """List all vacancies."""
    vacancies = Vacancy.objects.all().select_related('facility')
    
    # Apply role-based data filtering
    vacancies = apply_user_data_filters(vacancies, request.user, 'vacancy')
    
    # Filtering
    status_filter = request.GET.get('status')
    if status_filter:
        vacancies = vacancies.filter(status=status_filter)
    
    paginator = Paginator(vacancies, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status_choices': Vacancy.STATUS_CHOICES,
    }
    
    return render(request, 'nhwds/vacancies/list.html', context)


@login_required
@hr_or_admin_required
def vacancy_create(request):
    """Create a new vacancy."""
    if request.method == 'POST':
        form = VacancyForm(request.POST)
        if form.is_valid():
            vacancy = form.save()
            ip = get_user_ip(request)
            log_action(request.user, 'CREATE', f'Vacancy: {vacancy.vacancy_id}', 
                      f'Created vacancy: {vacancy.position_title}', ip)
            messages.success(request, 'Vacancy created successfully!')
            return redirect('vacancy_list')
    else:
        form = VacancyForm()
    
    return render(request, 'nhwds/vacancies/form.html', {'form': form, 'action': 'Create'})


# ============================================================================
# POSTING/TRANSFER WORKFLOW
# ============================================================================

@login_required
def posting_list(request):
    """List all postings with filtering."""
    postings = Posting.objects.all().select_related('worker', 'facility', 'requested_by')
    
    # Apply role-based data filtering
    postings = apply_user_data_filters(postings, request.user, 'posting')
    
    # Filtering
    status_filter = request.GET.get('status')
    if status_filter:
        postings = postings.filter(status=status_filter)
    province_filter = request.GET.get('province')
    if province_filter:
        postings = postings.filter(facility__province=province_filter)
    
    paginator = Paginator(postings, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status_choices': Posting.STATUS_CHOICES,
        'provinces': PROVINCES,
    }
    
    return render(request, 'nhwds/postings/list.html', context)


@login_required
@hr_or_admin_required
def posting_create(request):
    """Create a new posting request."""
    if request.method == 'POST':
        form = PostingForm(request.POST)
        if form.is_valid():
            posting = form.save(commit=False)
            posting.requested_by = request.user
            posting.save()
            ip = get_user_ip(request)
            log_action(request.user, 'CREATE', f'Posting: {posting.posting_id}', 
                      f'Requested posting for {posting.worker.name}', ip)
            messages.success(request, 'Posting request created successfully!')
            return redirect('posting_detail', posting_id=posting.posting_id)
    else:
        form = PostingForm()
    
    return render(request, 'nhwds/postings/form.html', {'form': form, 'action': 'Create'})


@login_required
def posting_detail(request, posting_id):
    """View posting details."""
    posting = get_object_or_404(Posting, posting_id=posting_id)
    if not user_can_view_object(request.user, posting, 'posting'):
        messages.error(request, 'You do not have permission to view this posting.')
        return redirect('dashboard')
    
    context = {
        'posting': posting,
    }
    
    return render(request, 'nhwds/postings/detail.html', context)


@login_required
@admin_required
def posting_review(request, posting_id):
    """Review and approve/reject a posting (admin only)."""
    posting = get_object_or_404(
        Posting.objects.select_related('worker', 'facility', 'vacancy'),
        posting_id=posting_id
    )
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'approve':
            posting.status = 'APPROVED'
            posting.approved_by = request.user
            posting.date_approved = timezone.now()
            posting.save()
            
            # Update worker status
            posting.worker.status = 'ASSIGNED'
            posting.worker.current_facility = posting.facility
            posting.worker.save()
            
            # Update vacancy status
            if posting.vacancy:
                posting.vacancy.status = 'FILLED'
                posting.vacancy.save()
            
            ip = get_user_ip(request)
            log_action(request.user, 'APPROVE', f'Posting: {posting.posting_id}', 
                      f'Approved posting for {posting.worker.name}', ip)
            messages.success(request, 'Posting approved successfully!')
        
        elif action == 'reject':
            posting.status = 'REJECTED'
            posting.reviewed_by = request.user
            posting.date_reviewed = timezone.now()
            posting.rejection_reason = request.POST.get('rejection_reason', '')
            posting.save()
            
            ip = get_user_ip(request)
            log_action(request.user, 'REJECT', f'Posting: {posting.posting_id}', 
                      f'Rejected posting for {posting.worker.name}', ip)
            messages.warning(request, 'Posting rejected.')
        
        return redirect('posting_detail', posting_id=posting.posting_id)
    
    return render(request, 'nhwds/postings/review.html', {'posting': posting})


# ============================================================================
# MATCHING ENGINE
# ============================================================================

@login_required
@hr_or_admin_required
def run_matching(request):
    """Run the automated matching algorithm."""
    if request.method == 'POST':
        min_score = float(request.POST.get('min_score', 3.0))
        auto_approve = request.POST.get('auto_approve') == 'on'
        
        results = run_auto_matching(
            user=request.user,
            min_score=min_score,
            auto_approve=auto_approve
        )
        
        ip = get_user_ip(request)
        log_action(request.user, 'ASSIGN', 'Matching Algorithm', 
                  f'Ran matching algorithm: {results["matches_found"]} matches found', ip)
        
        messages.success(request, 
                        f'Matching complete! {results["matches_found"]} matches found, '
                        f'{results["postings_created"]} postings created.')
        
        return render(request, 'nhwds/matching/results.html', {'results': results})
    
    # Show matching form
    open_vacancies = Vacancy.objects.filter(status='OPEN').count()
    available_workers = HealthWorker.objects.filter(status='AVAILABLE').count()
    
    context = {
        'open_vacancies': open_vacancies,
        'available_workers': available_workers,
    }
    
    return render(request, 'nhwds/matching/run.html', context)


# ============================================================================
# INCENTIVE MANAGEMENT
# ============================================================================

@login_required
def incentive_list(request):
    """List all incentives."""
    incentives = Incentive.objects.all().select_related('worker', 'posting')
    
    paginator = Paginator(incentives, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    
    return render(request, 'nhwds/incentives/list.html', context)


@login_required
@hr_or_admin_required
def incentive_create(request):
    """Create a new incentive."""
    if request.method == 'POST':
        form = IncentiveForm(request.POST)
        if form.is_valid():
            incentive = form.save()
            ip = get_user_ip(request)
            log_action(request.user, 'CREATE', f'Incentive: {incentive.incentive_id}', 
                      f'Created incentive for {incentive.worker.name}', ip)
            messages.success(request, 'Incentive created successfully!')
            return redirect('incentive_list')
    else:
        form = IncentiveForm()
    
    return render(request, 'nhwds/incentives/form.html', {'form': form, 'action': 'Create'})


# ============================================================================
# AUDIT TRAIL
# ============================================================================

@login_required
def audit_trail(request):
    """View audit trail logs."""
    logs = AuditTrail.objects.all().select_related('user').order_by('-timestamp')
    
    # Filtering
    action_filter = request.GET.get('action')
    user_filter = request.GET.get('user')
    
    if action_filter:
        logs = logs.filter(action_type=action_filter)
    if user_filter:
        logs = logs.filter(user__username=user_filter)
    
    paginator = Paginator(logs, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    users = AuditTrail.objects.values_list('user__username', flat=True).distinct()
    
    context = {
        'page_obj': page_obj,
        'action_choices': AuditTrail.ACTION_TYPES,
        'users': users,
    }
    
    return render(request, 'nhwds/audit/trail.html', context)


# ============================================================================
# EXPORT FUNCTIONS
# ============================================================================

@hr_or_admin_required
def export_postings_csv(request):
    """Export postings to CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="postings_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Posting ID', 'Worker', 'Facility', 'Status', 'Date Posted', 'Matching Score'])
    
    postings = Posting.objects.all().select_related('worker', 'facility')
    for posting in postings:
        writer.writerow([
            posting.posting_id,
            posting.worker.name,
            posting.facility.name,
            posting.status,
            posting.date_posted.strftime('%Y-%m-%d'),
            posting.matching_score or 'N/A'
        ])
    
    return response


# ============================================================================
# ADVANCED REPORTING
# ============================================================================

@login_required
def reports_dashboard(request):
    """Advanced reports dashboard."""
    context = {
        'page_title': 'Reports & Analytics',
        'provinces': PROVINCES,
    }
    return render(request, 'nhwds/reports/dashboard.html', context)


@login_required
def quarterly_report(request):
    """Generate quarterly posting report."""
    # Get quarter dates from request or use current quarter
    quarter_start = request.GET.get('start_date')
    quarter_end = request.GET.get('end_date')
    
    if not quarter_start or not quarter_end:
        # Default to last 3 months
        quarter_end = timezone.now()
        quarter_start = quarter_end - timedelta(days=90)
    else:
        quarter_start = datetime.strptime(quarter_start, '%Y-%m-%d')
        quarter_end = datetime.strptime(quarter_end, '%Y-%m-%d')
    
    generator = ReportGenerator()
    report = generator.generate_quarterly_posting_report(quarter_start, quarter_end)
    
    context = {
        'report': report,
        'quarter_start': quarter_start,
        'quarter_end': quarter_end
    }
    
    return render(request, 'nhwds/reports/quarterly.html', context)


@login_required
def vacancy_analysis(request):
    """Generate vacancy analysis report."""
    generator = ReportGenerator()
    report = generator.generate_vacancy_analysis_report()
    
    context = {
        'report': report
    }
    
    return render(request, 'nhwds/reports/vacancy_analysis.html', context)


@login_required
def workforce_distribution(request):
    """Generate workforce distribution report."""
    generator = ReportGenerator()
    report = generator.generate_workforce_distribution_report()
    
    context = {
        'report': report
    }
    
    return render(request, 'nhwds/reports/workforce_distribution.html', context)


@login_required
def nhwa_indicators(request):
    """Generate NHWA indicators report."""
    generator = ReportGenerator()
    report = generator.generate_nhwa_indicators_report()
    
    context = {
        'report': report
    }
    
    return render(request, 'nhwds/reports/nhwa_indicators.html', context)


@hr_or_admin_required
def export_workers_csv(request):
    """Export all workers to CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="workers_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Worker ID', 'Name', 'Qualification', 'Specialization', 
        'Status', 'Current Facility', 'Province', 'District',
        'Hardship Score', 'Years of Experience', 'Email', 'Phone'
    ])
    
    workers = HealthWorker.objects.all().select_related('current_facility')
    for worker in workers:
        writer.writerow([
            worker.worker_id,
            worker.name,
            worker.get_qualification_display(),
            worker.specialization or 'N/A',
            worker.get_status_display(),
            worker.current_facility.name if worker.current_facility else 'Unassigned',
            worker.province or 'N/A',
            worker.district or 'N/A',
            worker.hardship_score,
            worker.years_of_experience,
            worker.email or 'N/A',
            worker.phone_number or 'N/A'
        ])
    
    return response


@login_required
@role_required('FACILITY_MANAGER', 'ADMIN')
def facility_manager_dashboard(request):
    """Dashboard view for facility managers."""
    try:
        profile = request.user.profile
        
        # For facility managers, show only their assigned facilities
        # For now, show facilities in their province
        facilities = Facility.objects.all()
        
        if profile.role == 'FACILITY_MANAGER' and profile.province:
            facilities = facilities.filter(province=profile.province)
        
        # Calculate statistics
        total_facilities = facilities.count()
        total_staff = sum(f.current_staff_count for f in facilities)
        total_capacity = sum(f.total_staff_capacity for f in facilities)
        avg_fill_rate = (total_staff / total_capacity * 100) if total_capacity > 0 else 0
        
        # Open vacancies in managed facilities
        open_vacancies = Vacancy.objects.filter(
            facility__in=facilities,
            status='OPEN'
        ).count()
        
        # Recent postings for managed facilities
        recent_postings = Posting.objects.filter(
            facility__in=facilities
        ).select_related('worker', 'facility').order_by('-date_posted')[:10]
        
        # Facility performance
        facility_performance = []
        for facility in facilities:
            facility_performance.append({
                'facility': facility,
                'fill_rate': facility.fill_rate,
                'vacancy_count': facility.vacancy_count,
                'staff_count': facility.current_staff_count,
                'capacity': facility.total_staff_capacity
            })
        
        # Sort by fill rate (lowest first - needs attention)
        facility_performance.sort(key=lambda x: x['fill_rate'])
        
        context = {
            'profile': profile,
            'total_facilities': total_facilities,
            'total_staff': total_staff,
            'total_capacity': total_capacity,
            'avg_fill_rate': round(avg_fill_rate, 2),
            'open_vacancies': open_vacancies,
            'recent_postings': recent_postings,
            'facility_performance': facility_performance[:10],  # Top 10 needing attention
        }
        
        return render(request, 'nhwds/facility_manager/dashboard.html', context)
    
    except Exception as e:
        messages.error(request, f'Error loading dashboard: {str(e)}')
        return redirect('dashboard')


@hr_or_admin_required
def export_facilities_csv(request):
    """Export all facilities to CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="facilities_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Facility ID', 'Name', 'Type', 'Province', 'District',
        'Hardship Index', 'Workload Index', 'Total Capacity', 
        'Current Staff', 'Fill Rate %', 'Vacancies'
    ])
    
    facilities = Facility.objects.all()
    for facility in facilities:
        writer.writerow([
            facility.facility_id,
            facility.name,
            facility.get_facility_type_display(),
            facility.province,
            facility.district,
            facility.hardship_index,
            facility.workload_index,
            facility.total_staff_capacity,
            facility.current_staff_count,
            round(facility.fill_rate, 2),
            facility.vacancy_count
        ])

    return response


# ============================================================================
# PDF & EXCEL EXPORT VIEWS (Version 2.0)
# ============================================================================

from .utils.pdf_export import PDFExporter
from .utils.excel_export import ExcelExporter

# PDF Exports
@login_required
def quarterly_report_pdf(request):
    """Export quarterly report as PDF."""
    quarter_start = request.GET.get('start_date')
    quarter_end = request.GET.get('end_date')

    if not quarter_start or not quarter_end:
        quarter_end = timezone.now()
        quarter_start = quarter_end - timedelta(days=90)
    else:
        quarter_start = datetime.strptime(quarter_start, '%Y-%m-%d')
        quarter_end = datetime.strptime(quarter_end, '%Y-%m-%d')

    generator = ReportGenerator()
    report = generator.generate_quarterly_posting_report(quarter_start, quarter_end)

    exporter = PDFExporter()
    return exporter.generate_quarterly_report_pdf(report, quarter_start, quarter_end)


@login_required
def vacancy_analysis_pdf(request):
    """Export vacancy analysis as PDF."""
    generator = ReportGenerator()
    report = generator.generate_vacancy_analysis_report()

    exporter = PDFExporter()
    return exporter.generate_vacancy_analysis_pdf(report)


@login_required
def workforce_distribution_pdf(request):
    """Export workforce distribution as PDF."""
    generator = ReportGenerator()
    report = generator.generate_workforce_distribution_report()

    exporter = PDFExporter()
    return exporter.generate_workforce_distribution_pdf(report)


@login_required
def nhwa_indicators_pdf(request):
    """Export NHWA indicators as PDF."""
    generator = ReportGenerator()
    report = generator.generate_nhwa_indicators_report()

    exporter = PDFExporter()
    return exporter.generate_nhwa_indicators_pdf(report)


# Excel Exports
@login_required
def quarterly_report_excel(request):
    """Export quarterly report as Excel."""
    quarter_start = request.GET.get('start_date')
    quarter_end = request.GET.get('end_date')

    if not quarter_start or not quarter_end:
        quarter_end = timezone.now()
        quarter_start = quarter_end - timedelta(days=90)
    else:
        quarter_start = datetime.strptime(quarter_start, '%Y-%m-%d')
        quarter_end = datetime.strptime(quarter_end, '%Y-%m-%d')

    generator = ReportGenerator()
    report = generator.generate_quarterly_posting_report(quarter_start, quarter_end)

    exporter = ExcelExporter()
    return exporter.generate_quarterly_report_excel(report, quarter_start, quarter_end)


@login_required
def vacancy_analysis_excel(request):
    """Export vacancy analysis as Excel."""
    generator = ReportGenerator()
    report = generator.generate_vacancy_analysis_report()

    exporter = ExcelExporter()
    return exporter.generate_vacancy_analysis_excel(report)


@login_required
def workforce_distribution_excel(request):
    """Export workforce distribution as Excel."""
    generator = ReportGenerator()
    report = generator.generate_workforce_distribution_report()

    exporter = ExcelExporter()
    return exporter.generate_workforce_distribution_excel(report)


@login_required
def nhwa_indicators_excel(request):
    """Export NHWA indicators as Excel."""
    generator = ReportGenerator()
    report = generator.generate_nhwa_indicators_report()

    exporter = ExcelExporter()
    return exporter.generate_nhwa_indicators_excel(report)


# ============================================================================
# WORKER PORTAL (Self-Service for Health Workers)
# ============================================================================

@login_required
@role_required('WORKER')
def worker_portal(request):
    """Worker self-service portal dashboard."""
    try:
        worker = request.user.worker_profile
    except AttributeError:
        messages.error(request, 'Worker profile not found. Please contact administrator.')
        return redirect('dashboard')

    # Get worker's postings
    postings = worker.postings.all().order_by('-date_posted')[:10]

    # Get current assignment
    current_facility = worker.current_facility

    # Get available incentives
    incentives = worker.incentives.filter(is_active=True)

    context = {
        'worker': worker,
        'postings': postings,
        'current_facility': current_facility,
        'incentives': incentives,
    }

    return render(request, 'nhwds/worker_portal/dashboard.html', context)


@login_required
@role_required('WORKER')
def worker_preferences_update(request):
    """Update worker preferences for matching algorithm."""
    try:
        worker = request.user.worker_profile
    except AttributeError:
        messages.error(request, 'Worker profile not found.')
        return redirect('dashboard')

    if request.method == 'POST':
        worker.preferred_province = request.POST.get('preferred_province', '')
        worker.preferred_district = request.POST.get('preferred_district', '')
        worker.willing_to_relocate = request.POST.get('willing_to_relocate') == 'on'
        worker.preferred_facility_type = request.POST.get('preferred_facility_type', '')
        worker.hardship_score = float(request.POST.get('hardship_score', worker.hardship_score))
        worker.save()

        ip = get_user_ip(request)
        log_action(request.user, 'UPDATE', f'HealthWorker: {worker.worker_id}',
                  'Worker updated preferences', ip)

        messages.success(request, 'Your preferences have been updated successfully!')
        return redirect('worker_portal')

    context = {
        'worker': worker,
        'provinces': PROVINCES,
        'facility_types': Facility.FACILITY_TYPES,
    }

    return render(request, 'nhwds/worker_portal/preferences.html', context)


# ============================================================================
# ENHANCED AUDIT TRAIL EXPORT
# ============================================================================

@login_required
def audit_trail_export_csv(request):
    """Export audit trail to CSV with filtering."""
    logs = AuditTrail.objects.all().select_related('user').order_by('-timestamp')

    # Apply filters
    action_filter = request.GET.get('action')
    user_filter = request.GET.get('user')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if action_filter:
        logs = logs.filter(action_type=action_filter)
    if user_filter:
        logs = logs.filter(user__username=user_filter)
    if start_date:
        logs = logs.filter(timestamp__gte=datetime.strptime(start_date, '%Y-%m-%d'))
    if end_date:
        logs = logs.filter(timestamp__lte=datetime.strptime(end_date, '%Y-%m-%d'))

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="audit_trail.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Audit ID', 'Timestamp', 'User', 'Action Type', 'Target Record',
        'Details', 'IP Address'
    ])

    for log in logs:
        writer.writerow([
            log.audit_id,
            log.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            log.user.username if log.user else 'System',
            log.get_action_type_display(),
            log.target_record,
            log.details,
            log.ip_address or 'N/A'
        ])

    ip = get_user_ip(request)
    log_action(request.user, 'EXPORT', 'Audit Trail CSV',
              f'Exported {logs.count()} audit log records', ip)

    return response

