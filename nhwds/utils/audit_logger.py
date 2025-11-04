"""
Audit logging utility for tracking all major system actions.
Ensures transparency and accountability.
"""

from ..models import AuditTrail


def log_action(user, action_type, target_record, details=None, ip_address=None):
    """
    Log an action to the audit trail.
    
    Args:
        user: User who performed the action
        action_type: Type of action (CREATE, UPDATE, DELETE, etc.)
        target_record: Description or ID of the affected record
        details: Additional details about the action
        ip_address: IP address of the user
    
    Returns:
        AuditTrail: Created audit trail entry
    """
    audit_entry = AuditTrail.objects.create(
        user=user,
        action_type=action_type,
        target_record=target_record,
        details=details,
        ip_address=ip_address
    )
    
    return audit_entry


def get_user_ip(request):
    """
    Extract user's IP address from request.
    
    Args:
        request: Django HTTP request object
    
    Returns:
        str: IP address
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


class AuditMixin:
    """
    Mixin to add audit logging to views.
    """
    
    def log_create(self, request, instance):
        """Log creation of an object."""
        ip = get_user_ip(request)
        log_action(
            user=request.user,
            action_type='CREATE',
            target_record=f"{instance._meta.model_name}: {str(instance)}",
            details=f"Created new {instance._meta.verbose_name}",
            ip_address=ip
        )
    
    def log_update(self, request, instance):
        """Log update of an object."""
        ip = get_user_ip(request)
        log_action(
            user=request.user,
            action_type='UPDATE',
            target_record=f"{instance._meta.model_name}: {str(instance)}",
            details=f"Updated {instance._meta.verbose_name}",
            ip_address=ip
        )
    
    def log_delete(self, request, instance):
        """Log deletion of an object."""
        ip = get_user_ip(request)
        log_action(
            user=request.user,
            action_type='DELETE',
            target_record=f"{instance._meta.model_name}: {str(instance)}",
            details=f"Deleted {instance._meta.verbose_name}",
            ip_address=ip
        )
    
    def log_approve(self, request, instance):
        """Log approval action."""
        ip = get_user_ip(request)
        log_action(
            user=request.user,
            action_type='APPROVE',
            target_record=f"{instance._meta.model_name}: {str(instance)}",
            details=f"Approved {instance._meta.verbose_name}",
            ip_address=ip
        )
    
    def log_reject(self, request, instance):
        """Log rejection action."""
        ip = get_user_ip(request)
        log_action(
            user=request.user,
            action_type='REJECT',
            target_record=f"{instance._meta.model_name}: {str(instance)}",
            details=f"Rejected {instance._meta.verbose_name}",
            ip_address=ip
        )

