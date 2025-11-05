from django.urls import path
from . import views
import logging

logger = logging.getLogger(__name__)

logger.info("="*60)
logger.info("Loading NHWDS App URLs")
logger.info("="*60)

urlpatterns = [
    # Authentication
    path('', views.landing_page, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),

    # Password Reset
    path('password-reset/', views.password_reset_request, name='password_reset_request'),
    path('password-reset-confirm/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),

    # User Profile & Password Change
    path('profile/', views.user_profile, name='user_profile'),
    path('change-password/', views.change_password, name='change_password'),

    # Admin User Management
    path('user-management/', views.user_management, name='user_management'),
    path('user-management/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    path('user-management/<int:user_id>/delete/', views.user_delete, name='user_delete'),
    path('user-management/<int:user_id>/reset-password/', views.user_reset_password, name='user_reset_password'),
    path('user-management/bulk-actions/', views.user_bulk_actions, name='user_bulk_actions'),
    path('user-management/export-csv/', views.user_export_csv, name='user_export_csv'),
    path('user-management/import-csv/', views.user_import_csv, name='user_import_csv'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('analytics/', views.analytics_dashboard, name='analytics'),
    path('whoami/', views.whoami, name='whoami'),
    path('facility-manager-dashboard/', views.facility_manager_dashboard, name='facility_manager_dashboard'),
    
    # Health Workers
    path('workers/', views.worker_list, name='worker_list'),
    path('workers/create/', views.worker_create, name='worker_create'),
    path('workers/<str:worker_id>/', views.worker_detail, name='worker_detail'),
    path('workers/<str:worker_id>/update/', views.worker_update, name='worker_update'),
    path('workers/<str:worker_id>/delete/', views.worker_delete, name='worker_delete'),
    
    # Facilities
    path('facilities/', views.facility_list, name='facility_list'),
    path('facilities/create/', views.facility_create, name='facility_create'),
    path('facilities/<str:facility_id>/', views.facility_detail, name='facility_detail'),
    path('facilities/<str:facility_id>/update/', views.facility_update, name='facility_update'),
    
    # Vacancies
    path('vacancies/', views.vacancy_list, name='vacancy_list'),
    path('vacancies/create/', views.vacancy_create, name='vacancy_create'),
    
    # Postings
    path('postings/', views.posting_list, name='posting_list'),
    path('postings/create/', views.posting_create, name='posting_create'),
    path('postings/<str:posting_id>/', views.posting_detail, name='posting_detail'),
    path('postings/<str:posting_id>/review/', views.posting_review, name='posting_review'),
    
    # Matching Engine
    path('matching/', views.run_matching, name='run_matching'),
    
    # Incentives
    path('incentives/', views.incentive_list, name='incentive_list'),
    path('incentives/create/', views.incentive_create, name='incentive_create'),
    
    # Audit Trail
    path('audit/', views.audit_trail, name='audit_trail'),
    
    # Export
    path('export/postings/', views.export_postings_csv, name='export_postings'),
    path('export/workers/', views.export_workers_csv, name='export_workers'),
    path('export/facilities/', views.export_facilities_csv, name='export_facilities'),
    
    # Advanced Reports
    path('reports/', views.reports_dashboard, name='reports_dashboard'),
    path('reports/quarterly/', views.quarterly_report, name='quarterly_report'),
    path('reports/vacancy-analysis/', views.vacancy_analysis, name='vacancy_analysis'),
    path('reports/workforce-distribution/', views.workforce_distribution, name='workforce_distribution'),
    path('reports/nhwa-indicators/', views.nhwa_indicators, name='nhwa_indicators'),

    # PDF Export URLs (Version 2.0)
    path('reports/quarterly/pdf/', views.quarterly_report_pdf, name='quarterly_report_pdf'),
    path('reports/vacancy-analysis/pdf/', views.vacancy_analysis_pdf, name='vacancy_analysis_pdf'),
    path('reports/workforce-distribution/pdf/', views.workforce_distribution_pdf, name='workforce_distribution_pdf'),
    path('reports/nhwa-indicators/pdf/', views.nhwa_indicators_pdf, name='nhwa_indicators_pdf'),

    # Excel Export URLs (Version 2.0)
    path('reports/quarterly/excel/', views.quarterly_report_excel, name='quarterly_report_excel'),
    path('reports/vacancy-analysis/excel/', views.vacancy_analysis_excel, name='vacancy_analysis_excel'),
    path('reports/workforce-distribution/excel/', views.workforce_distribution_excel, name='workforce_distribution_excel'),
    path('reports/nhwa-indicators/excel/', views.nhwa_indicators_excel, name='nhwa_indicators_excel'),

    # Worker Portal URLs (Version 2.0)
    path('worker/portal/', views.worker_portal, name='worker_portal'),
    path('worker/preferences/', views.worker_preferences_update, name='worker_preferences'),

    # Enhanced Audit Trail (Version 2.0)
    path('audit/export/csv/', views.audit_trail_export_csv, name='audit_trail_export_csv'),
]

logger.info(f"NHWDS App URLs loaded: {len(urlpatterns)} URL patterns")
logger.info(f"Root URL (/) mapped to: {views.landing_page.__name__}")
logger.info(f"Landing page view location: {views.landing_page.__module__}")
logger.info("="*60)

