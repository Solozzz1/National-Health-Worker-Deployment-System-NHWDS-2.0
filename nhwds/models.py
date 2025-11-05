from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    """
    Extended user profile for role-based access control.
    Roles: Admin, HR Officer, Facility Manager, Worker, Viewer
    """
    ROLE_CHOICES = [
        ('ADMIN', 'Admin (MOHCC Head Office)'),
        ('HR_OFFICER', 'Provincial/District HR Officer'),
        ('FACILITY_MANAGER', 'Facility Manager'),
        ('WORKER', 'Health Worker'),
        ('VIEWER', 'System Viewer/Analyst'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='VIEWER')
    province = models.CharField(max_length=100, blank=True, null=True)
    district = models.CharField(max_length=100, blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"
    
    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"


class Facility(models.Model):
    """
    Health facility information including location and workload indicators.
    """
    FACILITY_TYPES = [
        ('HOSPITAL', 'Hospital'),
        ('CLINIC', 'Clinic'),
        ('HEALTH_CENTER', 'Health Center'),
        ('RURAL_HEALTH_CENTER', 'Rural Health Center'),
        ('DISTRICT_HOSPITAL', 'District Hospital'),
        ('PROVINCIAL_HOSPITAL', 'Provincial Hospital'),
        ('CENTRAL_HOSPITAL', 'Central Hospital'),
    ]
    
    facility_id = models.CharField(max_length=50, unique=True, primary_key=True)
    name = models.CharField(max_length=200)
    facility_type = models.CharField(max_length=30, choices=FACILITY_TYPES)
    province = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    address = models.TextField(blank=True, null=True)
    
    # Workload and hardship indicators
    hardship_index = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="Hardship score (0-10, higher = more hardship)"
    )
    workload_index = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="Workload proxy (0-10, higher = higher workload)"
    )
    
    # Staffing information
    total_staff_capacity = models.IntegerField(default=0)
    current_staff_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.facility_type})"
    
    @property
    def vacancy_count(self):
        return self.total_staff_capacity - self.current_staff_count
    
    @property
    def fill_rate(self):
        if self.total_staff_capacity > 0:
            return (self.current_staff_count / self.total_staff_capacity) * 100
        return 0
    
    class Meta:
        verbose_name = "Facility"
        verbose_name_plural = "Facilities"
        ordering = ['name']


class HealthWorker(models.Model):
    """
    Health worker registry with qualifications and deployment information.
    """
    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('ASSIGNED', 'Assigned'),
        ('ON_LEAVE', 'On Leave'),
        ('TRANSFERRED', 'Transferred'),
        ('RETIRED', 'Retired'),
    ]
    
    QUALIFICATION_CHOICES = [
        ('DOCTOR', 'Doctor'),
        ('NURSE', 'Nurse'),
        ('MIDWIFE', 'Midwife'),
        ('PHARMACIST', 'Pharmacist'),
        ('LAB_TECHNICIAN', 'Laboratory Technician'),
        ('RADIOGRAPHER', 'Radiographer'),
        ('ENVIRONMENTAL_HEALTH', 'Environmental Health Officer'),
        ('OTHER', 'Other'),
    ]
    
    worker_id = models.CharField(max_length=50, unique=True, primary_key=True)
    name = models.CharField(max_length=200)
    qualification = models.CharField(max_length=30, choices=QUALIFICATION_CHOICES)
    specialization = models.CharField(max_length=100, blank=True, null=True)
    
    # Current deployment
    current_facility = models.ForeignKey(
        Facility, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='current_staff'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='AVAILABLE')
    
    # Location preferences
    province = models.CharField(max_length=100, blank=True, null=True)
    district = models.CharField(max_length=100, blank=True, null=True)
    
    # Worker attributes
    hardship_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        default=5.0,
        help_text="Worker's tolerance for hardship (0-10, higher = more willing)"
    )
    years_of_experience = models.IntegerField(default=0)

    # Worker preferences (for matching algorithm)
    preferred_province = models.CharField(max_length=100, blank=True, null=True,
                                         help_text="Preferred province for deployment")
    preferred_district = models.CharField(max_length=100, blank=True, null=True,
                                         help_text="Preferred district for deployment")
    willing_to_relocate = models.BooleanField(default=True,
                                              help_text="Willing to relocate to different province")
    preferred_facility_type = models.CharField(max_length=30, blank=True, null=True,
                                               help_text="Preferred type of facility")

    # Link to user account (for worker portal access)
    user_account = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True,
                                       related_name='worker_profile',
                                       help_text="User account for worker portal access")

    # Contact information
    email = models.EmailField(blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} - {self.get_qualification_display()}"
    
    class Meta:
        verbose_name = "Health Worker"
        verbose_name_plural = "Health Workers"
        ordering = ['name']


class Vacancy(models.Model):
    """
    Open positions at health facilities.
    """
    STATUS_CHOICES = [
        ('OPEN', 'Open'),
        ('FILLED', 'Filled'),
        ('PENDING', 'Pending Assignment'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    vacancy_id = models.CharField(max_length=50, unique=True, primary_key=True)
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='vacancies')
    position_title = models.CharField(max_length=200)
    required_qualification = models.CharField(max_length=30, choices=HealthWorker.QUALIFICATION_CHOICES)
    required_specialization = models.CharField(max_length=100, blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')
    description = models.TextField(blank=True, null=True)
    
    created_on = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.position_title} at {self.facility.name}"
    
    class Meta:
        verbose_name = "Vacancy"
        verbose_name_plural = "Vacancies"
        ordering = ['-created_on']


class Posting(models.Model):
    """
    Staff deployment/transfer records with approval workflow.
    """
    STATUS_CHOICES = [
        ('REQUESTED', 'Requested'),
        ('UNDER_REVIEW', 'Under Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('CONFIRMED', 'Confirmed'),
    ]
    
    posting_id = models.CharField(max_length=50, unique=True, primary_key=True)
    worker = models.ForeignKey(HealthWorker, on_delete=models.CASCADE, related_name='postings')
    facility = models.ForeignKey(Facility, on_delete=models.CASCADE, related_name='postings')
    vacancy = models.ForeignKey(Vacancy, on_delete=models.SET_NULL, null=True, blank=True, related_name='postings')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='REQUESTED')
    
    # Workflow tracking
    requested_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='requested_postings'
    )
    reviewed_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='reviewed_postings'
    )
    approved_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='approved_postings'
    )
    
    # Dates
    date_posted = models.DateTimeField(auto_now_add=True)
    date_reviewed = models.DateTimeField(null=True, blank=True)
    date_approved = models.DateTimeField(null=True, blank=True)
    expected_start_date = models.DateField(null=True, blank=True)
    
    # Additional information
    notes = models.TextField(blank=True, null=True)
    rejection_reason = models.TextField(blank=True, null=True)
    
    # Matching score (for algorithm-generated postings)
    matching_score = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.worker.name} to {self.facility.name} ({self.status})"
    
    class Meta:
        verbose_name = "Posting"
        verbose_name_plural = "Postings"
        ordering = ['-date_posted']


class Incentive(models.Model):
    """
    Incentive tracking for hard-to-reach posts.
    """
    INCENTIVE_TYPES = [
        ('FINANCIAL', 'Financial Allowance'),
        ('HOUSING', 'Housing Support'),
        ('TRANSPORT', 'Transport Allowance'),
        ('EDUCATION', 'Education Support'),
        ('PROFESSIONAL_DEV', 'Professional Development'),
        ('OTHER', 'Other'),
    ]
    
    incentive_id = models.CharField(max_length=50, unique=True, primary_key=True)
    worker = models.ForeignKey(HealthWorker, on_delete=models.CASCADE, related_name='incentives')
    posting = models.ForeignKey(
        Posting, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='incentives'
    )
    
    incentive_type = models.CharField(max_length=30, choices=INCENTIVE_TYPES)
    value = models.DecimalField(max_digits=10, decimal_places=2, help_text="Monetary value or equivalent")
    description = models.TextField(blank=True, null=True)
    
    date_applied = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.get_incentive_type_display()} for {self.worker.name}"
    
    class Meta:
        verbose_name = "Incentive"
        verbose_name_plural = "Incentives"
        ordering = ['-date_applied']


class AuditTrail(models.Model):
    """
    Audit trail for transparency and accountability.
    Logs all major system actions.
    """
    ACTION_TYPES = [
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('APPROVE', 'Approve'),
        ('REJECT', 'Reject'),
        ('ASSIGN', 'Assign'),
        ('TRANSFER', 'Transfer'),
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('UNAUTHORIZED_ACCESS', 'Unauthorized Access Attempt'),
        ('SENSITIVE_ACTION', 'Sensitive Action'),
    ]
    
    audit_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action_type = models.CharField(max_length=30, choices=ACTION_TYPES)
    target_record = models.CharField(max_length=200, help_text="ID or description of affected record")
    details = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username if self.user else 'System'} - {self.action_type} - {self.timestamp}"
    
    class Meta:
        verbose_name = "Audit Trail"
        verbose_name_plural = "Audit Trails"
        ordering = ['-timestamp']


# Signal to automatically create UserProfile when User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Automatically create a UserProfile for newly created users.
    Ensures every user has a profile with a default VIEWER role.
    """
    if created:
        default_role = 'ADMIN' if instance.is_superuser else 'VIEWER'
        profile, _ = UserProfile.objects.get_or_create(
            user=instance,
            defaults={'role': default_role}
        )
        # If the user is a superuser, ensure role is ADMIN
        if instance.is_superuser and profile.role != 'ADMIN':
            profile.role = 'ADMIN'
            profile.save()


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """
    Save the user profile whenever the user is saved.
    Creates profile if it doesn't exist.
    """
    profile = getattr(instance, 'profile', None)
    if profile is None:
        # Create profile with appropriate default role
        default_role = 'ADMIN' if instance.is_superuser else 'VIEWER'
        profile, _ = UserProfile.objects.get_or_create(
            user=instance,
            defaults={'role': default_role}
        )
    # Ensure superusers always have ADMIN role
    if instance.is_superuser and profile.role != 'ADMIN':
        profile.role = 'ADMIN'
    profile.save()

