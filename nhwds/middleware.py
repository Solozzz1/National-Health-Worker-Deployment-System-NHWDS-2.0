"""
Custom middleware for NHWDS.
Implements role-based access control and permissions checking.
"""

from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages
from .utils.audit_logger import log_action, get_user_ip


class RoleBasedPermissionMiddleware:
    """
    Middleware to enforce role-based permissions.
    Restricts access to certain views based on user roles.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
        
        # Define role-based access rules
        # Format: 'url_name': ['allowed_role1', 'allowed_role2', ...]
        self.role_permissions = {
            # Admin-only views
            'worker_delete': ['ADMIN'],
            'register': ['ADMIN'],
            'posting_review': ['ADMIN'],
            'user_management': ['ADMIN'],
            'user_edit': ['ADMIN'],
            'user_delete': ['ADMIN'],
            'user_reset_password': ['ADMIN'],
            
            # Admin and HR Officer views (Create/Update/Delete)
            'worker_create': ['ADMIN', 'HR_OFFICER'],
            'worker_update': ['ADMIN', 'HR_OFFICER'],
            'facility_create': ['ADMIN', 'HR_OFFICER'],
            'facility_update': ['ADMIN', 'HR_OFFICER'],
            'vacancy_create': ['ADMIN', 'HR_OFFICER'],
            'vacancy_update': ['ADMIN', 'HR_OFFICER'],
            'posting_create': ['ADMIN', 'HR_OFFICER'],
            'posting_update': ['ADMIN', 'HR_OFFICER'],
            'run_matching': ['ADMIN', 'HR_OFFICER'],
            'matching_results': ['ADMIN', 'HR_OFFICER'],
            'incentive_create': ['ADMIN', 'HR_OFFICER'],
            'incentive_list': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER'],
            
            # All authenticated users can view
            'worker_list': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER'],
            'worker_detail': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER'],
            'facility_list': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER'],
            'facility_detail': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER'],
            'vacancy_list': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER'],
            'posting_list': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER', 'WORKER'],
            'posting_detail': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER', 'WORKER'],
            'dashboard': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER', 'WORKER'],
            'analytics': ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER'],

            # Audit and reports
            'audit_trail': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'audit_trail_export_csv': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'reports_dashboard': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'quarterly_report': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'vacancy_analysis': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'workforce_distribution': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'nhwa_indicators': ['ADMIN', 'HR_OFFICER', 'VIEWER'],

            # PDF & Excel Exports (Version 2.0)
            'quarterly_report_pdf': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'quarterly_report_excel': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'vacancy_analysis_pdf': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'vacancy_analysis_excel': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'workforce_distribution_pdf': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'workforce_distribution_excel': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'nhwa_indicators_pdf': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'nhwa_indicators_excel': ['ADMIN', 'HR_OFFICER', 'VIEWER'],

            # Worker Portal (Version 2.0)
            'worker_portal': ['WORKER'],
            'worker_preferences': ['WORKER'],

            # Facility Manager specific
            'facility_manager_dashboard': ['FACILITY_MANAGER', 'ADMIN'],

            # Export endpoints
            'export_postings': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'export_workers': ['ADMIN', 'HR_OFFICER', 'VIEWER'],
            'export_facilities': ['ADMIN', 'HR_OFFICER', 'VIEWER'],

            # User CSV actions
            'user_export_csv': ['ADMIN'],
            'user_import_csv': ['ADMIN'],
        }
    
    def __call__(self, request):
        # Process the request before the view
        if request.user.is_authenticated and hasattr(request, 'resolver_match') and request.resolver_match is not None:
            url_name = request.resolver_match.url_name
            
            # Check if this URL requires specific permissions
            if url_name in self.role_permissions:
                try:
                    # Superusers bypass all restrictions
                    if request.user.is_superuser:
                        return self.get_response(request)
                    
                    user_role = request.user.profile.role
                    allowed_roles = self.role_permissions[url_name]
                    
                    # Check if user's role is allowed
                    if user_role not in allowed_roles:
                        # Log unauthorized access attempt
                        ip = get_user_ip(request)
                        log_action(
                            request.user,
                            'UNAUTHORIZED_ACCESS',
                            f'Attempted to access {url_name}',
                            f'User role: {user_role}, Required: {allowed_roles}',
                            ip
                        )
                        
                        messages.error(
                            request,
                            'You do not have permission to access this page. '
                            f'Required role(s): {", ".join([r.replace("_", " ").title() for r in allowed_roles])}'
                        )
                        return redirect('dashboard')
                
                except AttributeError:
                    # User has no profile, redirect to dashboard
                    messages.warning(request, 'User profile not found. Please contact administrator.')
                    return redirect('dashboard')
        
        # Call the next middleware or view
        response = self.get_response(request)
        return response


class AuditMiddleware:
    """
    Middleware to automatically log important actions.
    This middleware tracks security-relevant events like authentication attempts.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Log security-relevant events
        if request.method == 'POST' and request.user.is_authenticated:
            # Get URL name safely
            url_name = None
            if hasattr(request, 'resolver_match') and request.resolver_match is not None:
                url_name = request.resolver_match.url_name
            
            # Log sensitive operations (detailed logging happens in views)
            sensitive_actions = [
                'worker_delete', 'posting_review', 'register'
            ]
            
            if url_name in sensitive_actions and response.status_code in [200, 302]:
                ip = get_user_ip(request)
                log_action(
                    request.user,
                    'SENSITIVE_ACTION',
                    f'Action: {url_name}',
                    f'User performed sensitive action: {url_name}',
                    ip
                )
        
        return response

