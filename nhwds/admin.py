from django.contrib import admin
from .models import (
    HealthWorker, Facility, Vacancy, Posting, 
    Incentive, AuditTrail, UserProfile
)


@admin.register(HealthWorker)
class HealthWorkerAdmin(admin.ModelAdmin):
    list_display = ['worker_id', 'name', 'qualification', 'current_facility', 'status', 'hardship_score']
    list_filter = ['status', 'qualification', 'province']
    search_fields = ['worker_id', 'name', 'qualification']
    ordering = ['name']


@admin.register(Facility)
class FacilityAdmin(admin.ModelAdmin):
    list_display = ['facility_id', 'name', 'facility_type', 'province', 'district', 'hardship_index', 'workload_index']
    list_filter = ['facility_type', 'province', 'district']
    search_fields = ['facility_id', 'name']
    ordering = ['name']


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ['vacancy_id', 'facility', 'position_title', 'status', 'created_on']
    list_filter = ['status', 'position_title']
    search_fields = ['vacancy_id', 'position_title', 'facility__name']
    ordering = ['-created_on']


@admin.register(Posting)
class PostingAdmin(admin.ModelAdmin):
    list_display = ['posting_id', 'worker', 'facility', 'status', 'date_posted', 'approved_by']
    list_filter = ['status', 'date_posted']
    search_fields = ['posting_id', 'worker__name', 'facility__name']
    ordering = ['-date_posted']


@admin.register(Incentive)
class IncentiveAdmin(admin.ModelAdmin):
    list_display = ['incentive_id', 'worker', 'incentive_type', 'value', 'date_applied']
    list_filter = ['incentive_type', 'date_applied']
    search_fields = ['incentive_id', 'worker__name']
    ordering = ['-date_applied']


@admin.register(AuditTrail)
class AuditTrailAdmin(admin.ModelAdmin):
    list_display = ['audit_id', 'user', 'action_type', 'timestamp', 'target_record']
    list_filter = ['action_type', 'timestamp']
    search_fields = ['user__username', 'action_type', 'target_record']
    ordering = ['-timestamp']
    readonly_fields = ['audit_id', 'user', 'action_type', 'timestamp', 'target_record', 'details']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'province', 'district', 'phone_number']
    list_filter = ['role', 'province']
    search_fields = ['user__username', 'user__email', 'phone_number']
    ordering = ['user__username']

