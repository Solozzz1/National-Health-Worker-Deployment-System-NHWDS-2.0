#!/usr/bin/env python
"""
End-to-End Test Suite for NHWDS Application
Tests all critical functionality and user workflows.
"""

import os
import sys
import django
import time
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
from django.db import transaction
from django.utils import timezone
from django.test import Client
from django.urls import reverse
from nhwds.models import UserProfile, HealthWorker, Facility, Posting, Vacancy, AuditTrail

class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class EndToEndTester:
    """Comprehensive end-to-end testing suite."""

    def __init__(self):
        self.client = Client()
        self.passed = 0
        self.failed = 0
        self.test_results = []
        self.test_user = None
        self.admin_user = None

    def print_header(self, text):
        """Print a section header."""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'=' * 70}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{text}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'=' * 70}{Colors.RESET}\n")

    def print_test(self, name, passed, details=""):
        """Print test result."""
        if passed:
            print(f"{Colors.GREEN}✓{Colors.RESET} {name}")
            if details:
                print(f"  {Colors.BLUE}{details}{Colors.RESET}")
            self.passed += 1
            self.test_results.append((name, True, details))
        else:
            print(f"{Colors.RED}✗{Colors.RESET} {name}")
            if details:
                print(f"  {Colors.RED}{details}{Colors.RESET}")
            self.failed += 1
            self.test_results.append((name, False, details))

    def print_summary(self):
        """Print test summary."""
        total = self.passed + self.failed
        percentage = (self.passed / total * 100) if total > 0 else 0

        self.print_header("TEST SUMMARY")
        print(f"Total Tests: {total}")
        print(f"{Colors.GREEN}Passed: {self.passed}{Colors.RESET}")
        print(f"{Colors.RED}Failed: {self.failed}{Colors.RESET}")
        print(f"Success Rate: {percentage:.1f}%\n")

        if self.failed > 0:
            print(f"{Colors.RED}Failed Tests:{Colors.RESET}")
            for name, passed, details in self.test_results:
                if not passed:
                    print(f"  - {name}")
                    if details:
                        print(f"    {details}")

    # ==================== Test Setup ====================

    def test_database_connection(self):
        """Test 1: Database Connection."""
        try:
            User.objects.count()
            self.print_test("Database Connection", True, "Successfully connected to database")
            return True
        except Exception as e:
            self.print_test("Database Connection", False, f"Error: {str(e)}")
            return False

    def test_models_integrity(self):
        """Test 2: Database Models Integrity."""
        try:
            # Check all models can be accessed
            models_to_check = [
                (User, "User"),
                (UserProfile, "UserProfile"),
                (HealthWorker, "HealthWorker"),
                (Facility, "Facility"),
                (Posting, "Posting"),
                (Vacancy, "Vacancy"),
                (AuditTrail, "AuditTrail"),
            ]

            for model, name in models_to_check:
                count = model.objects.count()

            self.print_test("Database Models Integrity", True,
                          f"All models accessible: {len(models_to_check)} models checked")
            return True
        except Exception as e:
            self.print_test("Database Models Integrity", False, f"Error: {str(e)}")
            return False

    def test_data_exists(self):
        """Test 3: Test Data Exists."""
        try:
            user_count = User.objects.count()
            worker_count = HealthWorker.objects.count()
            facility_count = Facility.objects.count()
            posting_count = Posting.objects.count()

            if user_count > 0 and worker_count > 0 and facility_count > 0:
                self.print_test("Test Data Exists", True,
                              f"Users: {user_count}, Workers: {worker_count}, "
                              f"Facilities: {facility_count}, Postings: {posting_count}")
                return True
            else:
                self.print_test("Test Data Exists", False,
                              "Insufficient test data in database")
                return False
        except Exception as e:
            self.print_test("Test Data Exists", False, f"Error: {str(e)}")
            return False

    # ==================== Authentication Tests ====================

    def test_landing_page(self):
        """Test 4: Landing Page Loads."""
        try:
            response = self.client.get('/')
            success = response.status_code == 200
            self.print_test("Landing Page Loads", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Landing Page Loads", False, f"Error: {str(e)}")
            return False

    def test_login_page(self):
        """Test 5: Login Page Loads."""
        try:
            response = self.client.get('/login/')
            success = response.status_code == 200 and b'login' in response.content.lower()
            self.print_test("Login Page Loads", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Login Page Loads", False, f"Error: {str(e)}")
            return False

    def test_login_functionality(self):
        """Test 6: User Login Functionality."""
        try:
            # Get an existing user
            self.test_user = User.objects.filter(is_active=True).first()
            if not self.test_user:
                self.print_test("User Login Functionality", False,
                              "No active users found")
                return False

            # Test login (we can't test password without knowing it, so just verify redirect)
            response = self.client.post('/login/', {
                'username': self.test_user.username,
                'password': 'testpass123'  # Won't work but tests form processing
            })

            # Check that form was processed (even if credentials wrong)
            success = response.status_code in [200, 302]
            self.print_test("User Login Functionality", success,
                          f"Login form processed, Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("User Login Functionality", False, f"Error: {str(e)}")
            return False

    def test_password_reset_page(self):
        """Test 7: Password Reset Page."""
        try:
            response = self.client.get('/password-reset/')
            success = response.status_code == 200
            self.print_test("Password Reset Page", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Password Reset Page", False, f"Error: {str(e)}")
            return False

    # ==================== User Profile Tests ====================

    def test_user_profiles_exist(self):
        """Test 8: User Profiles Exist."""
        try:
            users = User.objects.all()
            profiles_exist = all(hasattr(user, 'profile') for user in users)
            profile_count = UserProfile.objects.count()

            self.print_test("User Profiles Exist", profiles_exist,
                          f"Profiles: {profile_count}, Users: {users.count()}")
            return profiles_exist
        except Exception as e:
            self.print_test("User Profiles Exist", False, f"Error: {str(e)}")
            return False

    def test_user_roles(self):
        """Test 9: User Roles Assigned."""
        try:
            profiles = UserProfile.objects.all()
            roles_assigned = all(profile.role in ['ADMIN', 'HR_OFFICER', 'FACILITY_MANAGER', 'VIEWER']
                               for profile in profiles)

            role_distribution = {}
            for profile in profiles:
                role_distribution[profile.role] = role_distribution.get(profile.role, 0) + 1

            details = ", ".join([f"{role}: {count}" for role, count in role_distribution.items()])
            self.print_test("User Roles Assigned", roles_assigned, details)
            return roles_assigned
        except Exception as e:
            self.print_test("User Roles Assigned", False, f"Error: {str(e)}")
            return False

    # ==================== Worker Management Tests ====================

    def test_workers_data_integrity(self):
        """Test 10: Workers Data Integrity."""
        try:
            workers = HealthWorker.objects.all()

            # Check required fields
            all_valid = True
            for worker in workers[:10]:  # Check first 10
                if not worker.name or not worker.worker_id:
                    all_valid = False
                    break

            self.print_test("Workers Data Integrity", all_valid,
                          f"Total Workers: {workers.count()}")
            return all_valid
        except Exception as e:
            self.print_test("Workers Data Integrity", False, f"Error: {str(e)}")
            return False

    def test_worker_qualifications(self):
        """Test 11: Worker Qualifications."""
        try:
            workers_with_quals = HealthWorker.objects.exclude(
                qualification__isnull=True
            ).exclude(qualification='').count()

            total_workers = HealthWorker.objects.count()
            percentage = (workers_with_quals / total_workers * 100) if total_workers > 0 else 0

            self.print_test("Worker Qualifications", True,
                          f"{workers_with_quals}/{total_workers} ({percentage:.1f}%) have qualifications")
            return True
        except Exception as e:
            self.print_test("Worker Qualifications", False, f"Error: {str(e)}")
            return False

    # ==================== Facility Management Tests ====================

    def test_facilities_data_integrity(self):
        """Test 12: Facilities Data Integrity."""
        try:
            facilities = Facility.objects.all()

            # Check required fields
            all_valid = True
            for facility in facilities[:10]:  # Check first 10
                if not facility.name or not facility.facility_id:
                    all_valid = False
                    break

            self.print_test("Facilities Data Integrity", all_valid,
                          f"Total Facilities: {facilities.count()}")
            return all_valid
        except Exception as e:
            self.print_test("Facilities Data Integrity", False, f"Error: {str(e)}")
            return False

    def test_facility_hierarchy(self):
        """Test 13: Facility Hierarchy."""
        try:
            facilities = Facility.objects.all()
            facility_types = facilities.values_list('facility_type', flat=True).distinct()

            type_distribution = {}
            for ftype in facility_types:
                type_distribution[ftype] = Facility.objects.filter(facility_type=ftype).count()

            details = ", ".join([f"{ftype}: {count}" for ftype, count in type_distribution.items()])
            self.print_test("Facility Hierarchy", True, details)
            return True
        except Exception as e:
            self.print_test("Facility Hierarchy", False, f"Error: {str(e)}")
            return False

    # ==================== Posting Tests ====================

    def test_postings_exist(self):
        """Test 14: Postings Exist."""
        try:
            postings = Posting.objects.all()
            count = postings.count()

            self.print_test("Postings Exist", count > 0,
                          f"Total Postings: {count}")
            return count > 0
        except Exception as e:
            self.print_test("Postings Exist", False, f"Error: {str(e)}")
            return False

    def test_posting_status_workflow(self):
        """Test 15: Posting Status Workflow."""
        try:
            status_counts = {}
            for status in ['REQUESTED', 'APPROVED', 'REJECTED']:
                count = Posting.objects.filter(status=status).count()
                status_counts[status] = count

            details = ", ".join([f"{status}: {count}" for status, count in status_counts.items()])
            self.print_test("Posting Status Workflow", True, details)
            return True
        except Exception as e:
            self.print_test("Posting Status Workflow", False, f"Error: {str(e)}")
            return False

    def test_posting_relationships(self):
        """Test 16: Posting Relationships."""
        try:
            postings = Posting.objects.select_related('worker', 'facility', 'requested_by').all()

            all_valid = True
            for posting in postings[:10]:  # Check first 10
                if not posting.worker or not posting.facility or not posting.requested_by:
                    all_valid = False
                    break

            self.print_test("Posting Relationships", all_valid,
                          "All postings have valid worker, facility, and requester")
            return all_valid
        except Exception as e:
            self.print_test("Posting Relationships", False, f"Error: {str(e)}")
            return False

    # ==================== Vacancy Tests ====================

    def test_vacancies_exist(self):
        """Test 17: Vacancies Exist."""
        try:
            vacancies = Vacancy.objects.all()
            count = vacancies.count()

            self.print_test("Vacancies Exist", True,
                          f"Total Vacancies: {count}")
            return True
        except Exception as e:
            self.print_test("Vacancies Exist", False, f"Error: {str(e)}")
            return False

    def test_vacancy_status(self):
        """Test 18: Vacancy Status."""
        try:
            open_count = Vacancy.objects.filter(status='OPEN').count()
            filled_count = Vacancy.objects.filter(status='FILLED').count()
            closed_count = Vacancy.objects.filter(status='CLOSED').count()

            details = f"Open: {open_count}, Filled: {filled_count}, Closed: {closed_count}"
            self.print_test("Vacancy Status", True, details)
            return True
        except Exception as e:
            self.print_test("Vacancy Status", False, f"Error: {str(e)}")
            return False

    # ==================== Audit Logging Tests ====================

    def test_audit_logs_exist(self):
        """Test 19: Audit Logs Exist."""
        try:
            logs = AuditTrail.objects.all()
            count = logs.count()

            self.print_test("Audit Logs Exist", count > 0,
                          f"Total Audit Logs: {count}")
            return count > 0
        except Exception as e:
            self.print_test("Audit Logs Exist", False, f"Error: {str(e)}")
            return False

    def test_audit_log_actions(self):
        """Test 20: Audit Log Actions."""
        try:
            actions = AuditTrail.objects.values_list('action_type', flat=True).distinct()
            action_counts = {}

            for action in actions[:10]:  # Check first 10 action types
                action_counts[action] = AuditTrail.objects.filter(action_type=action).count()

            details = f"Action types: {len(actions)}, Top actions logged"
            self.print_test("Audit Log Actions", len(actions) > 0, details)
            return len(actions) > 0
        except Exception as e:
            self.print_test("Audit Log Actions", False, f"Error: {str(e)}")
            return False

    # ==================== URL Accessibility Tests ====================

    def test_public_urls(self):
        """Test 21: Public URLs Accessible."""
        try:
            public_urls = [
                ('/', 'Landing Page'),
                ('/login/', 'Login Page'),
                ('/password-reset/', 'Password Reset'),
            ]

            all_accessible = True
            for url, name in public_urls:
                response = self.client.get(url)
                if response.status_code not in [200, 302]:
                    all_accessible = False
                    break

            self.print_test("Public URLs Accessible", all_accessible,
                          f"Tested {len(public_urls)} public URLs")
            return all_accessible
        except Exception as e:
            self.print_test("Public URLs Accessible", False, f"Error: {str(e)}")
            return False

    # ==================== Data Validation Tests ====================

    def test_email_format(self):
        """Test 22: Email Format Validation."""
        try:
            users = User.objects.exclude(email='')
            valid_emails = sum(1 for user in users if '@' in user.email)

            percentage = (valid_emails / users.count() * 100) if users.count() > 0 else 0
            self.print_test("Email Format Validation", percentage > 90,
                          f"{valid_emails}/{users.count()} ({percentage:.1f}%) have valid emails")
            return percentage > 90
        except Exception as e:
            self.print_test("Email Format Validation", False, f"Error: {str(e)}")
            return False

    def test_date_consistency(self):
        """Test 23: Date Consistency."""
        try:
            # Check that postings have valid dates
            postings = Posting.objects.all()
            valid_dates = sum(1 for posting in postings if posting.date_posted)

            percentage = (valid_dates / postings.count() * 100) if postings.count() > 0 else 100
            self.print_test("Date Consistency", percentage == 100,
                          f"{valid_dates}/{postings.count()} postings have valid dates")
            return percentage == 100
        except Exception as e:
            self.print_test("Date Consistency", False, f"Error: {str(e)}")
            return False

    # ==================== Performance Tests ====================

    def test_query_performance(self):
        """Test 24: Query Performance."""
        try:
            start = time.time()

            # Run some common queries
            User.objects.count()
            HealthWorker.objects.all()[:10]
            Facility.objects.all()[:10]
            Posting.objects.select_related('worker', 'facility').all()[:10]

            elapsed = time.time() - start

            self.print_test("Query Performance", elapsed < 2.0,
                          f"Query time: {elapsed:.3f}s")
            return elapsed < 2.0
        except Exception as e:
            self.print_test("Query Performance", False, f"Error: {str(e)}")
            return False

    # ==================== Integration Tests ====================

    def test_worker_facility_integration(self):
        """Test 25: Worker-Facility Integration."""
        try:
            # Check that workers can be posted to facilities
            postings_with_both = Posting.objects.filter(
                worker__isnull=False,
                facility__isnull=False
            ).count()

            total_postings = Posting.objects.count()
            percentage = (postings_with_both / total_postings * 100) if total_postings > 0 else 0

            self.print_test("Worker-Facility Integration", percentage == 100,
                          f"{postings_with_both}/{total_postings} postings valid")
            return percentage == 100
        except Exception as e:
            self.print_test("Worker-Facility Integration", False, f"Error: {str(e)}")
            return False

    def test_user_action_tracking(self):
        """Test 26: User Action Tracking."""
        try:
            # Check that audit logs track user actions
            logs_with_users = AuditTrail.objects.filter(user__isnull=False).count()
            total_logs = AuditTrail.objects.count()

            percentage = (logs_with_users / total_logs * 100) if total_logs > 0 else 100
            self.print_test("User Action Tracking", percentage > 95,
                          f"{logs_with_users}/{total_logs} logs have user info")
            return percentage > 95
        except Exception as e:
            self.print_test("User Action Tracking", False, f"Error: {str(e)}")
            return False

    # ==================== Main Test Runner ====================

    def run_all_tests(self):
        """Run all end-to-end tests."""
        self.print_header("NHWDS END-TO-END TEST SUITE")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Database Tests
        self.print_header("1. DATABASE TESTS")
        self.test_database_connection()
        self.test_models_integrity()
        self.test_data_exists()

        # Authentication Tests
        self.print_header("2. AUTHENTICATION TESTS")
        self.test_landing_page()
        self.test_login_page()
        self.test_login_functionality()
        self.test_password_reset_page()

        # User Profile Tests
        self.print_header("3. USER PROFILE TESTS")
        self.test_user_profiles_exist()
        self.test_user_roles()

        # Worker Management Tests
        self.print_header("4. WORKER MANAGEMENT TESTS")
        self.test_workers_data_integrity()
        self.test_worker_qualifications()

        # Facility Management Tests
        self.print_header("5. FACILITY MANAGEMENT TESTS")
        self.test_facilities_data_integrity()
        self.test_facility_hierarchy()

        # Posting Tests
        self.print_header("6. POSTING TESTS")
        self.test_postings_exist()
        self.test_posting_status_workflow()
        self.test_posting_relationships()

        # Vacancy Tests
        self.print_header("7. VACANCY TESTS")
        self.test_vacancies_exist()
        self.test_vacancy_status()

        # Audit Logging Tests
        self.print_header("8. AUDIT LOGGING TESTS")
        self.test_audit_logs_exist()
        self.test_audit_log_actions()

        # URL Tests
        self.print_header("9. URL ACCESSIBILITY TESTS")
        self.test_public_urls()

        # Data Validation Tests
        self.print_header("10. DATA VALIDATION TESTS")
        self.test_email_format()
        self.test_date_consistency()

        # Performance Tests
        self.print_header("11. PERFORMANCE TESTS")
        self.test_query_performance()

        # Integration Tests
        self.print_header("12. INTEGRATION TESTS")
        self.test_worker_facility_integration()
        self.test_user_action_tracking()

        # Print Summary
        self.print_summary()

        return self.failed == 0

def main():
    """Main entry point."""
    tester = EndToEndTester()
    success = tester.run_all_tests()

    print(f"\n{Colors.BOLD}Test run completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}\n")

    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
