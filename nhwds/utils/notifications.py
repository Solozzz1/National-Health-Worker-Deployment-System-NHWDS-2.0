"""
Email notification system for NHWDS.
Sends automated emails for workflow updates and system events.
"""

from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils.html import strip_tags


class EmailNotificationService:
    """
    Handle all email notifications in the system.
    Configured to work with Django's email backend.
    """
    
    def __init__(self):
        self.from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@nhwds.gov.zw')
    
    def send_posting_created_notification(self, posting):
        """
        Send notification when a new posting is created.
        
        Args:
            posting: Posting instance
        """
        subject = f'New Posting Request: {posting.posting_id}'
        
        # Determine recipients
        recipients = []
        if posting.requested_by and posting.requested_by.email:
            recipients.append(posting.requested_by.email)
        
        # Get admins for approval
        from django.contrib.auth.models import User
        admin_users = User.objects.filter(profile__role='ADMIN', email__isnull=False)
        for admin in admin_users:
            if admin.email:
                recipients.append(admin.email)
        
        if not recipients:
            return  # No recipients to send to
        
        context = {
            'posting': posting,
            'worker': posting.worker,
            'facility': posting.facility,
        }
        
        # Render HTML email
        html_message = self._render_template('emails/posting_created.html', context)
        plain_message = strip_tags(html_message)
        
        # Send email
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=self.from_email,
                recipient_list=recipients,
                html_message=html_message,
                fail_silently=True
            )
        except Exception as e:
            # Log error but don't fail the request
            print(f"Email notification failed: {e}")
    
    def send_posting_approved_notification(self, posting):
        """
        Send notification when a posting is approved.
        
        Args:
            posting: Posting instance
        """
        subject = f'Posting Approved: {posting.posting_id}'
        
        recipients = []
        if posting.worker.email:
            recipients.append(posting.worker.email)
        if posting.requested_by and posting.requested_by.email:
            recipients.append(posting.requested_by.email)
        
        if not recipients:
            return
        
        context = {
            'posting': posting,
            'worker': posting.worker,
            'facility': posting.facility,
            'approved_by': posting.approved_by,
        }
        
        html_message = self._render_template('emails/posting_approved.html', context)
        plain_message = strip_tags(html_message)
        
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=self.from_email,
                recipient_list=recipients,
                html_message=html_message,
                fail_silently=True
            )
        except Exception as e:
            print(f"Email notification failed: {e}")
    
    def send_posting_rejected_notification(self, posting):
        """
        Send notification when a posting is rejected.
        
        Args:
            posting: Posting instance
        """
        subject = f'Posting Rejected: {posting.posting_id}'
        
        recipients = []
        if posting.requested_by and posting.requested_by.email:
            recipients.append(posting.requested_by.email)
        
        if not recipients:
            return
        
        context = {
            'posting': posting,
            'worker': posting.worker,
            'facility': posting.facility,
            'reviewed_by': posting.reviewed_by,
            'rejection_reason': posting.rejection_reason,
        }
        
        html_message = self._render_template('emails/posting_rejected.html', context)
        plain_message = strip_tags(html_message)
        
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=self.from_email,
                recipient_list=recipients,
                html_message=html_message,
                fail_silently=True
            )
        except Exception as e:
            print(f"Email notification failed: {e}")
    
    def send_worker_assignment_notification(self, posting):
        """
        Send notification to worker about their assignment.
        
        Args:
            posting: Posting instance
        """
        if not posting.worker.email:
            return
        
        subject = f'New Assignment: {posting.facility.name}'
        
        context = {
            'posting': posting,
            'worker': posting.worker,
            'facility': posting.facility,
        }
        
        html_message = self._render_template('emails/worker_assignment.html', context)
        plain_message = strip_tags(html_message)
        
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=self.from_email,
                recipient_list=[posting.worker.email],
                html_message=html_message,
                fail_silently=True
            )
        except Exception as e:
            print(f"Email notification failed: {e}")
    
    def send_vacancy_filled_notification(self, vacancy, posting):
        """
        Notify facility managers when a vacancy is filled.
        
        Args:
            vacancy: Vacancy instance
            posting: Related Posting instance
        """
        subject = f'Vacancy Filled: {vacancy.position_title}'
        
        # Get facility managers
        from django.contrib.auth.models import User
        facility_managers = User.objects.filter(
            profile__role='FACILITY_MANAGER',
            email__isnull=False
        )
        
        recipients = [fm.email for fm in facility_managers if fm.email]
        
        if not recipients:
            return
        
        context = {
            'vacancy': vacancy,
            'posting': posting,
            'worker': posting.worker,
            'facility': vacancy.facility,
        }
        
        html_message = self._render_template('emails/vacancy_filled.html', context)
        plain_message = strip_tags(html_message)
        
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=self.from_email,
                recipient_list=recipients,
                html_message=html_message,
                fail_silently=True
            )
        except Exception as e:
            print(f"Email notification failed: {e}")
    
    def send_matching_results_notification(self, results, user):
        """
        Send notification about matching algorithm results.
        
        Args:
            results: Dictionary of matching results
            user: User who ran the matching
        """
        if not user.email:
            return
        
        subject = f'Matching Algorithm Results: {results["matches_found"]} Matches Found'
        
        context = {
            'results': results,
            'user': user,
        }
        
        html_message = self._render_template('emails/matching_results.html', context)
        plain_message = strip_tags(html_message)
        
        try:
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=self.from_email,
                recipient_list=[user.email],
                html_message=html_message,
                fail_silently=True
            )
        except Exception as e:
            print(f"Email notification failed: {e}")
    
    def _render_template(self, template_name, context):
        """
        Render an email template.
        
        Args:
            template_name: Path to template
            context: Template context dict
        
        Returns:
            str: Rendered HTML
        """
        try:
            return render_to_string(template_name, context)
        except Exception as e:
            # Fallback to plain text if template doesn't exist
            return f"Notification from NHWDS. Details: {context}"


# Convenience functions for easy import
def notify_posting_created(posting):
    """Send posting created notification."""
    service = EmailNotificationService()
    service.send_posting_created_notification(posting)


def notify_posting_approved(posting):
    """Send posting approved notification."""
    service = EmailNotificationService()
    service.send_posting_approved_notification(posting)


def notify_posting_rejected(posting):
    """Send posting rejected notification."""
    service = EmailNotificationService()
    service.send_posting_rejected_notification(posting)


def notify_worker_assignment(posting):
    """Send worker assignment notification."""
    service = EmailNotificationService()
    service.send_worker_assignment_notification(posting)


def notify_vacancy_filled(vacancy, posting):
    """Send vacancy filled notification."""
    service = EmailNotificationService()
    service.send_vacancy_filled_notification(vacancy, posting)


def notify_matching_results(results, user):
    """Send matching results notification."""
    service = EmailNotificationService()
    service.send_matching_results_notification(results, user)

