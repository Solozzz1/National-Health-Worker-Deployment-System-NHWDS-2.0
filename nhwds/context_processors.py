"""
Context processors for NHWDS.
Makes user role and permissions available in all templates.
"""

def user_role_processor(request):
    """
    Add user role and permission checks to template context.
    This makes role-based UI elements easy to implement.
    """
    context = {
        'user_role': None,
        'is_admin': False,
        'is_hr_officer': False,
        'is_facility_manager': False,
        'is_viewer': False,
        'can_create_workers': False,
        'can_update_workers': False,
        'can_delete_workers': False,
        'can_create_facilities': False,
        'can_create_postings': False,
        'can_review_postings': False,
        'can_run_matching': False,
        'can_view_audit': False,
        'can_create_users': False,
    }
    
    if request.user.is_authenticated:
        try:
            profile = request.user.profile
            role = profile.role
            
            context['user_role'] = role
            context['user_profile'] = profile
            context['user_province'] = profile.province
            context['user_district'] = profile.district
            
            # Role flags
            context['is_admin'] = role == 'ADMIN' or request.user.is_superuser
            context['is_hr_officer'] = role == 'HR_OFFICER'
            context['is_facility_manager'] = role == 'FACILITY_MANAGER'
            context['is_viewer'] = role == 'VIEWER'
            
            # Permission flags
            context['can_create_workers'] = role in ['ADMIN', 'HR_OFFICER']
            context['can_update_workers'] = role in ['ADMIN', 'HR_OFFICER']
            context['can_delete_workers'] = role == 'ADMIN'
            context['can_create_facilities'] = role in ['ADMIN', 'HR_OFFICER']
            context['can_create_postings'] = role in ['ADMIN', 'HR_OFFICER']
            context['can_review_postings'] = role == 'ADMIN'
            context['can_run_matching'] = role in ['ADMIN', 'HR_OFFICER']
            context['can_view_audit'] = role in ['ADMIN', 'HR_OFFICER', 'VIEWER']
            context['can_create_users'] = role == 'ADMIN'
            context['can_manage_incentives'] = role in ['ADMIN', 'HR_OFFICER']
            context['can_generate_reports'] = role in ['ADMIN', 'HR_OFFICER', 'VIEWER']
            
        except AttributeError:
            # User has no profile
            pass
    
    return context

