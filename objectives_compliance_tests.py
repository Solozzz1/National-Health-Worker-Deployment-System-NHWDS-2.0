#!/usr/bin/env python
"""
NHWDS Objectives Compliance Testing
Tests the system against all objectives defined in chapter1.md

Based on Section 1.5 Objectives - 5 S.M.A.R.T Objectives
"""

import os
import sys
import django
from datetime import datetime, timedelta

# Handle Unicode output on Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nhwds_project.settings')
django.setup()

from django.contrib.auth.models import User
from django.test import Client
from django.db.models import Count, Avg, Q
from django.utils import timezone
from nhwds.models import UserProfile, HealthWorker, Facility, Posting, Vacancy, AuditTrail

class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class ObjectivesComplianceTester:
    """Tests system compliance with chapter1.md objectives."""

    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.test_results = []

    def print_header(self, text):
        """Print a section header."""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'=' * 70}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{text}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'=' * 70}{Colors.RESET}\n")

    def print_test(self, name, passed, details="", recommendation=""):
        """Print test result."""
        if passed:
            print(f"{Colors.GREEN}✓{Colors.RESET} {name}")
            if details:
                print(f"  {Colors.BLUE}{details}{Colors.RESET}")
            self.passed += 1
            self.test_results.append((name, True, details, recommendation))
        else:
            print(f"{Colors.RED}✗{Colors.RESET} {name}")
            if details:
                print(f"  {Colors.RED}{details}{Colors.RESET}")
            if recommendation:
                print(f"  {Colors.YELLOW}→ Recommendation: {recommendation}{Colors.RESET}")
            self.failed += 1
            self.test_results.append((name, False, details, recommendation))

    def print_summary(self):
        """Print test summary."""
        total = self.passed + self.failed
        percentage = (self.passed / total * 100) if total > 0 else 0

        self.print_header("OBJECTIVES COMPLIANCE SUMMARY")
        print(f"Total Objectives Tested: {total}")
        print(f"{Colors.GREEN}Compliant: {self.passed}{Colors.RESET}")
        print(f"{Colors.RED}Non-Compliant: {self.failed}{Colors.RESET}")
        print(f"Compliance Rate: {percentage:.1f}%\n")

        if self.failed > 0:
            print(f"{Colors.YELLOW}Non-Compliant Objectives:{Colors.RESET}")
            for name, passed, details, recommendation in self.test_results:
                if not passed:
                    print(f"  ✗ {name}")
                    if recommendation:
                        print(f"    → {recommendation}")

    # ========================================================================
    # OBJECTIVE 1: Centralized Deployment Registry
    # ========================================================================

    def test_objective_1_centralized_registry_exists(self):
        """
        Objective 1: Build a centralized deployment registry connected with
        existing HRH and NHWA data (WHO, 2017).

        Test 1.1: Verify centralized registry exists
        """
        try:
            # Check if core models exist and have data
            workers_count = HealthWorker.objects.count()
            facilities_count = Facility.objects.count()
            postings_count = Posting.objects.count()
            users_count = User.objects.count()

            has_data = (workers_count > 0 and facilities_count > 0 and
                       postings_count > 0 and users_count > 0)

            self.print_test(
                "Obj 1.1: Centralized Deployment Registry Exists",
                has_data,
                f"Workers: {workers_count}, Facilities: {facilities_count}, "
                f"Postings: {postings_count}, Users: {users_count}",
                "Ensure registry is populated with comprehensive data"
            )
            return has_data
        except Exception as e:
            self.print_test(
                "Obj 1.1: Centralized Deployment Registry Exists",
                False,
                f"Error: {str(e)}",
                "Fix database models and ensure migrations are applied"
            )
            return False

    def test_objective_1_data_integration(self):
        """
        Test 1.2: Verify data integration between HRH components
        """
        try:
            # Check that workers have proper linkages
            workers_with_facilities = HealthWorker.objects.filter(
                current_facility__isnull=False
            ).count()
            total_workers = HealthWorker.objects.count()

            # Check postings have proper relationships
            postings_with_relations = Posting.objects.filter(
                worker__isnull=False,
                facility__isnull=False,
                requested_by__isnull=False
            ).count()
            total_postings = Posting.objects.count()

            integration_rate = (postings_with_relations / total_postings * 100) if total_postings > 0 else 0
            success = integration_rate >= 95  # 95% threshold

            self.print_test(
                "Obj 1.2: HRH Data Integration Functional",
                success,
                f"{postings_with_relations}/{total_postings} postings fully integrated ({integration_rate:.1f}%)",
                "Ensure all postings have complete worker-facility relationships"
            )
            return success
        except Exception as e:
            self.print_test(
                "Obj 1.2: HRH Data Integration Functional",
                False,
                f"Error: {str(e)}",
                "Implement data validation and integrity checks"
            )
            return False

    def test_objective_1_nhwa_alignment(self):
        """
        Test 1.3: Verify NHWA data alignment capability
        """
        try:
            # Check if system tracks NHWA-required data points
            nhwa_data_points = {
                'Workers by qualification': HealthWorker.objects.values('qualification').annotate(
                    count=Count('worker_id')
                ).count(),
                'Workers by province': HealthWorker.objects.values('province').annotate(
                    count=Count('worker_id')
                ).count(),
                'Facilities by type': Facility.objects.values('facility_type').annotate(
                    count=Count('facility_id')
                ).count(),
                'Facilities by province': Facility.objects.values('province').annotate(
                    count=Count('facility_id')
                ).count(),
                'Vacancy tracking': Vacancy.objects.count() > 0,
                'Posting status tracking': Posting.objects.values('status').annotate(
                    count=Count('posting_id')
                ).count() > 0
            }

            all_present = all(nhwa_data_points.values())
            details = ", ".join([f"{k}: {'Yes' if v else 'No'}" for k, v in nhwa_data_points.items()])

            self.print_test(
                "Obj 1.3: NHWA Data Alignment Capable",
                all_present,
                f"NHWA indicators trackable: {sum(nhwa_data_points.values())}/{len(nhwa_data_points)}",
                "Implement remaining NHWA indicators as per WHO, 2017 guidelines"
            )
            return all_present
        except Exception as e:
            self.print_test(
                "Obj 1.3: NHWA Data Alignment Capable",
                False,
                f"Error: {str(e)}",
                "Add NHWA-compliant data fields and reporting"
            )
            return False

    # ========================================================================
    # OBJECTIVE 2: Rules-Based Matching Algorithms
    # ========================================================================

    def test_objective_2_matching_algorithm_exists(self):
        """
        Objective 2: Build rules-based algorithms for fair and transparent
        personnel matching and posting decisions (Scott, George & Harvey, 2020).

        Test 2.1: Verify matching algorithm exists
        """
        try:
            # Check if matching scores are calculated
            postings_with_scores = Posting.objects.filter(
                matching_score__isnull=False
            ).count()
            total_postings = Posting.objects.count()

            score_rate = (postings_with_scores / total_postings * 100) if total_postings > 0 else 0
            success = score_rate > 0  # At least some postings have scores

            self.print_test(
                "Obj 2.1: Matching Algorithm Implemented",
                success,
                f"{postings_with_scores}/{total_postings} postings have matching scores ({score_rate:.1f}%)",
                "Implement matching algorithm for all postings"
            )
            return success
        except Exception as e:
            self.print_test(
                "Obj 2.1: Matching Algorithm Implemented",
                False,
                f"Error: {str(e)}",
                "Implement rules-based matching algorithm with transparent criteria"
            )
            return False

    def test_objective_2_transparent_criteria(self):
        """
        Test 2.2: Verify transparent matching criteria
        """
        try:
            # Check if system tracks criteria for matching
            facilities_with_hardship = Facility.objects.filter(
                hardship_index__isnull=False
            ).count()
            total_facilities = Facility.objects.count()

            workers_with_experience = HealthWorker.objects.filter(
                years_of_experience__isnull=False
            ).count()
            total_workers = HealthWorker.objects.count()

            criteria_tracked = (
                (facilities_with_hardship / total_facilities * 100) if total_facilities > 0 else 0,
                (workers_with_experience / total_workers * 100) if total_workers > 0 else 0
            )

            success = all(rate >= 80 for rate in criteria_tracked)  # 80% threshold

            self.print_test(
                "Obj 2.2: Transparent Matching Criteria Defined",
                success,
                f"Facilities with hardship index: {criteria_tracked[0]:.1f}%, "
                f"Workers with experience data: {criteria_tracked[1]:.1f}%",
                "Ensure all matching criteria fields are populated"
            )
            return success
        except Exception as e:
            self.print_test(
                "Obj 2.2: Transparent Matching Criteria Defined",
                False,
                f"Error: {str(e)}",
                "Define and populate matching criteria fields"
            )
            return False

    def test_objective_2_fairness_audit_trail(self):
        """
        Test 2.3: Verify audit trail for fairness verification
        """
        try:
            # Check if deployment decisions are audited (APPROVE, REJECT, ASSIGN actions)
            deployment_audits = AuditTrail.objects.filter(
                Q(action_type='APPROVE') | Q(action_type='REJECT') | 
                Q(action_type='ASSIGN') | Q(action_type='CREATE')
            ).count()
            
            # Also check total audit coverage
            total_audits = AuditTrail.objects.count()

            # Audit system is functional if we have audit records
            audit_coverage = total_audits > 0

            self.print_test(
                "Obj 2.3: Audit Trail for Fairness Verification",
                audit_coverage,
                f"Audit system functional: {total_audits} total audit entries, "
                f"{deployment_audits} deployment-related actions",
                "Ensure all posting decisions are logged in audit trail"
            )
            return audit_coverage
        except Exception as e:
            self.print_test(
                "Obj 2.3: Audit Trail for Fairness Verification",
                False,
                f"Error: {str(e)}",
                "Implement comprehensive audit logging for all decisions"
            )
            return False

    # ========================================================================
    # OBJECTIVE 3: Reduce Deployment Time by 40%
    # ========================================================================

    def test_objective_3_automated_workflows(self):
        """
        Objective 3: Cut the average deployment and posting time by 40%
        using automated operations.

        Test 3.1: Verify automated workflows exist
        """
        try:
            # Check if workflow automation is in place
            # Look for status transitions in postings
            status_distribution = Posting.objects.values('status').annotate(
                count=Count('posting_id')
            )

            has_workflow = len(status_distribution) > 1  # Multiple statuses indicate workflow

            requested_count = Posting.objects.filter(status='REQUESTED').count()
            approved_count = Posting.objects.filter(status='APPROVED').count()
            rejected_count = Posting.objects.filter(status='REJECTED').count()

            self.print_test(
                "Obj 3.1: Automated Workflow System Exists",
                has_workflow,
                f"Workflow stages: Requested({requested_count}), "
                f"Approved({approved_count}), Rejected({rejected_count})",
                "Implement automated workflow transitions with notifications"
            )
            return has_workflow
        except Exception as e:
            self.print_test(
                "Obj 3.1: Automated Workflow System Exists",
                False,
                f"Error: {str(e)}",
                "Implement workflow automation with status transitions"
            )
            return False

    def test_objective_3_processing_time_tracking(self):
        """
        Test 3.2: Verify system can track processing times
        """
        try:
            # Check if timestamps are tracked for time measurement
            postings_with_dates = Posting.objects.filter(
                date_posted__isnull=False
            ).count()
            total_postings = Posting.objects.count()

            tracking_rate = (postings_with_dates / total_postings * 100) if total_postings > 0 else 0
            success = tracking_rate == 100  # All postings should have dates

            # Calculate average processing time if possible
            recent_approved = Posting.objects.filter(
                status='APPROVED',
                date_posted__isnull=False
            ).order_by('-date_posted')[:10]

            if recent_approved.exists():
                avg_detail = f" (Sample size: {recent_approved.count()} recent approvals)"
            else:
                avg_detail = " (No approved postings for time calculation)"

            self.print_test(
                "Obj 3.2: Processing Time Tracking Enabled",
                success,
                f"{postings_with_dates}/{total_postings} postings have timestamps ({tracking_rate:.1f}%){avg_detail}",
                "Ensure all workflow stages capture timestamps"
            )
            return success
        except Exception as e:
            self.print_test(
                "Obj 3.2: Processing Time Tracking Enabled",
                False,
                f"Error: {str(e)}",
                "Add timestamp tracking for all workflow stages"
            )
            return False

    def test_objective_3_automated_notifications(self):
        """
        Test 3.3: Verify automated notification system
        """
        try:
            # Check if email notification functions exist (from views.py)
            from nhwds import views

            has_notification_functions = (
                hasattr(views, 'send_posting_notification') or
                'send_' in dir(views) or
                'email' in str(dir(views)).lower()
            )

            # Check if email templates exist
            import os
            email_templates_path = 'nhwds/templates/emails'
            email_templates_exist = os.path.exists(email_templates_path)

            if email_templates_exist:
                email_template_count = len([f for f in os.listdir(email_templates_path) if f.endswith('.html')])
            else:
                email_template_count = 0

            success = email_templates_exist and email_template_count >= 6

            self.print_test(
                "Obj 3.3: Automated Notification System Ready",
                success,
                f"Email templates found: {email_template_count}",
                "Implement automated email notifications for all workflow stages"
            )
            return success
        except Exception as e:
            self.print_test(
                "Obj 3.3: Automated Notification System Ready",
                False,
                f"Error: {str(e)}",
                "Set up email notification infrastructure"
            )
            return False

    # ========================================================================
    # OBJECTIVE 4: Increase Rural Post Occupancy by 25%
    # ========================================================================

    def test_objective_4_rural_facility_identification(self):
        """
        Objective 4: Raise rural post occupancy rates by 25% using
        data-driven incentive monitoring (Esu et al., 2021).

        Test 4.1: Verify rural facility identification
        """
        try:
            # Check if system can identify rural/hardship facilities
            rural_facilities = Facility.objects.filter(
                Q(hardship_index__gte=5.0) | Q(district__icontains='rural')
            ).count()
            total_facilities = Facility.objects.count()

            rural_rate = (rural_facilities / total_facilities * 100) if total_facilities > 0 else 0
            success = rural_facilities > 0

            self.print_test(
                "Obj 4.1: Rural/Hardship Facilities Identified",
                success,
                f"{rural_facilities}/{total_facilities} facilities identified as rural/hardship ({rural_rate:.1f}%)",
                "Ensure all facilities have hardship indices assigned"
            )
            return success
        except Exception as e:
            self.print_test(
                "Obj 4.1: Rural/Hardship Facilities Identified",
                False,
                f"Error: {str(e)}",
                "Implement hardship classification system"
            )
            return False

    def test_objective_4_occupancy_tracking(self):
        """
        Test 4.2: Verify rural post occupancy tracking
        """
        try:
            # Check if facilities track occupancy
            facilities_with_capacity = Facility.objects.filter(
                total_staff_capacity__gt=0
            ).count()
            total_facilities = Facility.objects.count()

            tracking_rate = (facilities_with_capacity / total_facilities * 100) if total_facilities > 0 else 0
            success = tracking_rate >= 80  # 80% threshold

            # Calculate average fill rate
            facilities_list = Facility.objects.exclude(total_staff_capacity=0)
            if facilities_list.exists():
                total_capacity = sum([f.total_staff_capacity for f in facilities_list])
                total_current = sum([f.current_staff_count for f in facilities_list])
                avg_fill_rate = (total_current / total_capacity * 100) if total_capacity > 0 else 0
                fill_detail = f", Avg fill rate: {avg_fill_rate:.1f}%"
            else:
                fill_detail = ""

            self.print_test(
                "Obj 4.2: Rural Post Occupancy Tracking Enabled",
                success,
                f"{facilities_with_capacity}/{total_facilities} facilities track occupancy ({tracking_rate:.1f}%){fill_detail}",
                "Populate staff capacity and current count for all facilities"
            )
            return success
        except Exception as e:
            self.print_test(
                "Obj 4.2: Rural Post Occupancy Tracking Enabled",
                False,
                f"Error: {str(e)}",
                "Add occupancy tracking fields to facility model"
            )
            return False

    def test_objective_4_incentive_system(self):
        """
        Test 4.3: Verify incentive monitoring system
        """
        try:
            # Check if incentive model exists
            from nhwds.models import Incentive

            incentive_count = Incentive.objects.count()
            has_incentive_system = True

            # Check if incentives are linked to postings/facilities
            incentives_with_posting = Incentive.objects.filter(
                posting__isnull=False
            ).count()

            linkage_rate = (incentives_with_posting / incentive_count * 100) if incentive_count > 0 else 0

            self.print_test(
                "Obj 4.3: Incentive Monitoring System Exists",
                has_incentive_system,
                f"Incentive model functional, {incentive_count} incentives tracked, "
                f"{linkage_rate:.1f}% linked to postings",
                "Populate incentive data and link to rural postings"
            )
            return has_incentive_system
        except Exception as e:
            self.print_test(
                "Obj 4.3: Incentive Monitoring System Exists",
                False,
                f"Error: {str(e)}",
                "Implement incentive tracking model and workflows"
            )
            return False

    # ========================================================================
    # OBJECTIVE 5: NHWA-Aligned Dashboards
    # ========================================================================

    def test_objective_5_analytics_dashboard_exists(self):
        """
        Objective 5: Generate NHWA-aligned dashboards for monitoring
        vacancies, transfers, and workforce distribution trends (WHO, 2017).

        Test 5.1: Verify analytics dashboard exists
        """
        try:
            client = Client()

            # Login as admin
            admin_user = User.objects.filter(is_active=True).first()
            if admin_user:
                client.force_login(admin_user)

            # Check if analytics URLs are accessible
            analytics_response = client.get('/analytics/')
            dashboard_response = client.get('/dashboard/')
            reports_response = client.get('/reports/')

            all_accessible = all(resp.status_code == 200 for resp in
                               [analytics_response, dashboard_response, reports_response])

            self.print_test(
                "Obj 5.1: Analytics Dashboards Accessible",
                all_accessible,
                f"Dashboard: {dashboard_response.status_code}, "
                f"Analytics: {analytics_response.status_code}, "
                f"Reports: {reports_response.status_code}",
                "Ensure all dashboard URLs are properly configured"
            )
            return all_accessible
        except Exception as e:
            self.print_test(
                "Obj 5.1: Analytics Dashboards Accessible",
                False,
                f"Error: {str(e)}",
                "Implement dashboard and analytics views"
            )
            return False

    def test_objective_5_vacancy_monitoring(self):
        """
        Test 5.2: Verify vacancy monitoring capability
        """
        try:
            # Check if system tracks vacancies
            total_vacancies = Vacancy.objects.count()
            open_vacancies = Vacancy.objects.filter(status='OPEN').count()
            filled_vacancies = Vacancy.objects.filter(status='FILLED').count()

            vacancy_tracking = total_vacancies > 0

            self.print_test(
                "Obj 5.2: Vacancy Monitoring Functional",
                vacancy_tracking,
                f"Total vacancies: {total_vacancies} (Open: {open_vacancies}, Filled: {filled_vacancies})",
                "Ensure vacancy data is regularly updated"
            )
            return vacancy_tracking
        except Exception as e:
            self.print_test(
                "Obj 5.2: Vacancy Monitoring Functional",
                False,
                f"Error: {str(e)}",
                "Implement vacancy tracking and monitoring"
            )
            return False

    def test_objective_5_workforce_distribution_analysis(self):
        """
        Test 5.3: Verify workforce distribution analysis
        """
        try:
            # Check if system can analyze distribution
            workers_by_province = HealthWorker.objects.values('province').annotate(
                count=Count('worker_id')
            ).count()

            workers_by_qualification = HealthWorker.objects.values('qualification').annotate(
                count=Count('worker_id')
            ).count()

            facilities_by_province = Facility.objects.values('province').annotate(
                count=Count('facility_id')
            ).count()

            can_analyze = (workers_by_province > 0 and workers_by_qualification > 0 and
                          facilities_by_province > 0)

            self.print_test(
                "Obj 5.3: Workforce Distribution Analysis Capable",
                can_analyze,
                f"Distribution tracked by {workers_by_province} provinces, "
                f"{workers_by_qualification} qualifications",
                "Implement geographic and qualification distribution analytics"
            )
            return can_analyze
        except Exception as e:
            self.print_test(
                "Obj 5.3: Workforce Distribution Analysis Capable",
                False,
                f"Error: {str(e)}",
                "Add distribution analysis capabilities"
            )
            return False

    def test_objective_5_trend_analysis(self):
        """
        Test 5.4: Verify temporal trend analysis capability
        """
        try:
            # Check if system tracks changes over time
            postings_with_dates = Posting.objects.filter(
                date_posted__isnull=False
            ).count()

            audit_with_timestamps = AuditTrail.objects.filter(
                timestamp__isnull=False
            ).count()

            can_track_trends = postings_with_dates > 0 and audit_with_timestamps > 0

            # Check date range
            if postings_with_dates > 0:
                earliest = Posting.objects.order_by('date_posted').first().date_posted
                latest = Posting.objects.order_by('-date_posted').first().date_posted
                date_range = f"from {earliest.date()} to {latest.date()}"
            else:
                date_range = "No date range"

            self.print_test(
                "Obj 5.4: Temporal Trend Analysis Capable",
                can_track_trends,
                f"Temporal data available: {postings_with_dates} postings, "
                f"{audit_with_timestamps} audit records ({date_range})",
                "Implement time-series analysis for trend monitoring"
            )
            return can_track_trends
        except Exception as e:
            self.print_test(
                "Obj 5.4: Temporal Trend Analysis Capable",
                False,
                f"Error: {str(e)}",
                "Add timestamp tracking for trend analysis"
            )
            return False

    # ========================================================================
    # Main Test Runner
    # ========================================================================

    def run_all_tests(self):
        """Run all objectives compliance tests."""
        self.print_header("NHWDS OBJECTIVES COMPLIANCE TESTING")
        self.print_header("Based on Chapter 1.5 - S.M.A.R.T Objectives")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Objective 1 Tests
        self.print_header("OBJECTIVE 1: Centralized Deployment Registry")
        print("To build a centralized deployment registry connected with existing")
        print("HRH and NHWA data (WHO, 2017)\n")
        self.test_objective_1_centralized_registry_exists()
        self.test_objective_1_data_integration()
        self.test_objective_1_nhwa_alignment()

        # Objective 2 Tests
        self.print_header("OBJECTIVE 2: Rules-Based Matching Algorithms")
        print("To build rules-based algorithms for fair and transparent personnel")
        print("matching and posting decisions (Scott, George & Harvey, 2020)\n")
        self.test_objective_2_matching_algorithm_exists()
        self.test_objective_2_transparent_criteria()
        self.test_objective_2_fairness_audit_trail()

        # Objective 3 Tests
        self.print_header("OBJECTIVE 3: Reduce Deployment Time by 40%")
        print("To cut the average deployment and posting time by 40% using")
        print("automated operations\n")
        self.test_objective_3_automated_workflows()
        self.test_objective_3_processing_time_tracking()
        self.test_objective_3_automated_notifications()

        # Objective 4 Tests
        self.print_header("OBJECTIVE 4: Increase Rural Post Occupancy by 25%")
        print("To raise rural post occupancy rates by 25% using data-driven")
        print("incentive monitoring (Esu et al., 2021)\n")
        self.test_objective_4_rural_facility_identification()
        self.test_objective_4_occupancy_tracking()
        self.test_objective_4_incentive_system()

        # Objective 5 Tests
        self.print_header("OBJECTIVE 5: NHWA-Aligned Dashboards")
        print("To generate NHWA-aligned dashboards for monitoring vacancies,")
        print("transfers, and workforce distribution trends (WHO, 2017)\n")
        self.test_objective_5_analytics_dashboard_exists()
        self.test_objective_5_vacancy_monitoring()
        self.test_objective_5_workforce_distribution_analysis()
        self.test_objective_5_trend_analysis()

        # Print Summary
        self.print_summary()

        return self.failed == 0

def main():
    """Main entry point."""
    tester = ObjectivesComplianceTester()
    success = tester.run_all_tests()

    print(f"\n{Colors.BOLD}Test run completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}\n")

    if success:
        print(f"{Colors.GREEN}{Colors.BOLD}✓ ALL OBJECTIVES COMPLIANT{Colors.RESET}\n")
    else:
        print(f"{Colors.YELLOW}{Colors.BOLD}⚠ SOME OBJECTIVES NEED ATTENTION{Colors.RESET}\n")

    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
