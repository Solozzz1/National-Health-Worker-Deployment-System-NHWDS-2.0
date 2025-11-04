"""
Custom decorators for NHWDS.
Provides role-based access control decorators.
"""

from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_required(*allowed_roles):
    """
    Decorator to restrict view access based on user roles.
    
    Usage:
        @role_required('ADMIN', 'HR_OFFICER')
        def my_view(request):
            ...
    
    Args:
        *allowed_roles: Variable number of allowed role names
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Please log in to access this page.')
                return redirect('login')
            
            try:
                user_role = request.user.profile.role
                
                if user_role in allowed_roles or request.user.is_superuser:
                    return view_func(request, *args, **kwargs)
                else:
                    messages.error(
                        request,
                        f'Access denied. This page requires one of the following roles: '
                        f'{", ".join([r.replace("_", " ").title() for r in allowed_roles])}'
                    )
                    return redirect('dashboard')
            
            except AttributeError:
                messages.error(request, 'User profile not found. Please contact administrator.')
                return redirect('dashboard')
        
        return wrapper
    return decorator


def admin_required(view_func):
    """
    Decorator for admin-only views.
    Shortcut for @role_required('ADMIN')
    """
    return role_required('ADMIN')(view_func)


def hr_or_admin_required(view_func):
    """
    Decorator for HR Officer or Admin views.
    Shortcut for @role_required('ADMIN', 'HR_OFFICER')
    """
    return role_required('ADMIN', 'HR_OFFICER')(view_func)

