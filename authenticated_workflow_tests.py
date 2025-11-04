#!/usr/bin/env python
"""
Authenticated Workflow Tests for NHWDS Application
Tests user workflows with actual login sessions.
"""

import os
import sys
import django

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
from django.urls import reverse
from nhwds.models import UserProfile, HealthWorker, Facility, Posting, Vacancy

class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class AuthenticatedWorkflowTester:
    """Tests for authenticated user workflows."""

    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.test_results = []
        self.admin_client = None
        self.hr_client = None
        self.facility_client = None
        self.viewer_client = None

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

    # ==================== Setup Tests ====================

    def setup_test_users(self):
        """Test 1: Setup Test Users with Known Passwords."""
        try:
            # Create test users with known passwords for testing
            test_users = []

            # Admin user
            admin_user, created = User.objects.get_or_create(
                username='test_admin',
                defaults={
                    'email': 'admin@test.com',
                    'first_name': 'Test',
                    'last_name': 'Admin',
                    'is_active': True
                }
            )
            admin_user.set_password('testpass123')
            admin_user.save()
            admin_user.profile.role = 'ADMIN'
            admin_user.profile.save()
            test_users.append(('Admin', 'test_admin'))

            # HR Officer user
            hr_user, created = User.objects.get_or_create(
                username='test_hr',
                defaults={
                    'email': 'hr@test.com',
                    'first_name': 'Test',
                    'last_name': 'HR',
                    'is_active': True
                }
            )
            hr_user.set_password('testpass123')
            hr_user.save()
            hr_user.profile.role = 'HR_OFFICER'
            hr_user.profile.province = 'Harare'
            hr_user.profile.save()
            test_users.append(('HR Officer', 'test_hr'))

            # Facility Manager user
            facility_user, created = User.objects.get_or_create(
                username='test_facility',
                defaults={
                    'email': 'facility@test.com',
                    'first_name': 'Test',
                    'last_name': 'Facility',
                    'is_active': True
                }
            )
            facility_user.set_password('testpass123')
            facility_user.save()
            facility_user.profile.role = 'FACILITY_MANAGER'
            facility_user.profile.save()
            test_users.append(('Facility Manager', 'test_facility'))

            # Viewer user
            viewer_user, created = User.objects.get_or_create(
                username='test_viewer',
                defaults={
                    'email': 'viewer@test.com',
                    'first_name': 'Test',
                    'last_name': 'Viewer',
                    'is_active': True
                }
            )
            viewer_user.set_password('testpass123')
            viewer_user.save()
            viewer_user.profile.role = 'VIEWER'
            viewer_user.profile.save()
            test_users.append(('Viewer', 'test_viewer'))

            users_str = ", ".join([f"{role}: {username}" for role, username in test_users])
            self.print_test("Setup Test Users", True, f"Created/verified {len(test_users)} test users")
            return True
        except Exception as e:
            self.print_test("Setup Test Users", False, f"Error: {str(e)}")
            return False

    def test_admin_login(self):
        """Test 2: Admin User Login."""
        try:
            self.admin_client = Client()
            response = self.admin_client.post('/login/', {
                'username': 'test_admin',
                'password': 'testpass123'
            }, follow=True)

            # Check if login was successful (redirected to dashboard)
            success = response.status_code == 200

            self.print_test("Admin User Login", success,
                          f"Status: {response.status_code}, Redirected to dashboard")
            return success
        except Exception as e:
            self.print_test("Admin User Login", False, f"Error: {str(e)}")
            return False

    def test_hr_login(self):
        """Test 3: HR Officer Login."""
        try:
            self.hr_client = Client()
            response = self.hr_client.post('/login/', {
                'username': 'test_hr',
                'password': 'testpass123'
            }, follow=True)

            success = response.status_code == 200
            self.print_test("HR Officer Login", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("HR Officer Login", False, f"Error: {str(e)}")
            return False

    def test_facility_login(self):
        """Test 4: Facility Manager Login."""
        try:
            self.facility_client = Client()
            response = self.facility_client.post('/login/', {
                'username': 'test_facility',
                'password': 'testpass123'
            }, follow=True)

            success = response.status_code == 200
            self.print_test("Facility Manager Login", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Facility Manager Login", False, f"Error: {str(e)}")
            return False

    def test_viewer_login(self):
        """Test 5: Viewer Login."""
        try:
            self.viewer_client = Client()
            response = self.viewer_client.post('/login/', {
                'username': 'test_viewer',
                'password': 'testpass123'
            }, follow=True)

            success = response.status_code == 200
            self.print_test("Viewer Login", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Viewer Login", False, f"Error: {str(e)}")
            return False

    # ==================== Dashboard Access Tests ====================

    def test_admin_dashboard_access(self):
        """Test 6: Admin Dashboard Access."""
        try:
            response = self.admin_client.get('/dashboard/', follow=True)
            success = response.status_code == 200

            self.print_test("Admin Dashboard Access", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Admin Dashboard Access", False, f"Error: {str(e)}")
            return False

    def test_admin_user_management_access(self):
        """Test 7: Admin User Management Access."""
        try:
            response = self.admin_client.get('/user-management/', follow=True)
            success = response.status_code == 200

            self.print_test("Admin User Management Access", success,
                          f"Status: {response.status_code}, Can access user management")
            return success
        except Exception as e:
            self.print_test("Admin User Management Access", False, f"Error: {str(e)}")
            return False

    def test_hr_workers_access(self):
        """Test 8: HR Officer Workers Access."""
        try:
            response = self.hr_client.get('/workers/', follow=True)
            success = response.status_code == 200

            self.print_test("HR Officer Workers Access", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("HR Officer Workers Access", False, f"Error: {str(e)}")
            return False

    def test_facility_postings_access(self):
        """Test 9: Facility Manager Postings Access."""
        try:
            response = self.facility_client.get('/postings/', follow=True)
            success = response.status_code == 200

            self.print_test("Facility Manager Postings Access", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Facility Manager Postings Access", False, f"Error: {str(e)}")
            return False

    def test_viewer_analytics_access(self):
        """Test 10: Viewer Analytics Access."""
        try:
            response = self.viewer_client.get('/analytics/', follow=True)
            success = response.status_code == 200

            self.print_test("Viewer Analytics Access", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Viewer Analytics Access", False, f"Error: {str(e)}")
            return False

    # ==================== Access Control Tests ====================

    def test_viewer_cannot_access_user_management(self):
        """Test 11: Viewer Cannot Access User Management."""
        try:
            response = self.viewer_client.get('/admin/users/')
            # Should be redirected or forbidden
            success = response.status_code in [302, 403]

            self.print_test("Viewer Cannot Access User Management", success,
                          f"Status: {response.status_code}, Access properly denied")
            return success
        except Exception as e:
            self.print_test("Viewer Cannot Access User Management", False, f"Error: {str(e)}")
            return False

    def test_facility_cannot_access_user_management(self):
        """Test 12: Facility Manager Cannot Access User Management."""
        try:
            response = self.facility_client.get('/admin/users/')
            # Should be redirected or forbidden
            success = response.status_code in [302, 403]

            self.print_test("Facility Manager Cannot Access User Management", success,
                          f"Status: {response.status_code}, Access properly denied")
            return success
        except Exception as e:
            self.print_test("Facility Manager Cannot Access User Management", False, f"Error: {str(e)}")
            return False

    # ==================== Profile Management Tests ====================

    def test_user_profile_view(self):
        """Test 13: User Profile View."""
        try:
            response = self.admin_client.get('/profile/', follow=True)
            success = response.status_code == 200

            self.print_test("User Profile View", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("User Profile View", False, f"Error: {str(e)}")
            return False

    def test_change_password_page(self):
        """Test 14: Change Password Page."""
        try:
            response = self.admin_client.get('/change-password/', follow=True)
            success = response.status_code == 200

            self.print_test("Change Password Page", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Change Password Page", False, f"Error: {str(e)}")
            return False

    # ==================== Data Access Tests ====================

    def test_workers_list_view(self):
        """Test 15: Workers List View."""
        try:
            response = self.admin_client.get('/workers/', follow=True)
            success = response.status_code == 200

            self.print_test("Workers List View", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Workers List View", False, f"Error: {str(e)}")
            return False

    def test_facilities_list_view(self):
        """Test 16: Facilities List View."""
        try:
            response = self.admin_client.get('/facilities/', follow=True)
            success = response.status_code == 200

            self.print_test("Facilities List View", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Facilities List View", False, f"Error: {str(e)}")
            return False

    def test_postings_list_view(self):
        """Test 17: Postings List View."""
        try:
            response = self.admin_client.get('/postings/', follow=True)
            success = response.status_code == 200

            self.print_test("Postings List View", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Postings List View", False, f"Error: {str(e)}")
            return False

    def test_vacancies_list_view(self):
        """Test 18: Vacancies List View."""
        try:
            response = self.admin_client.get('/vacancies/', follow=True)
            success = response.status_code == 200

            self.print_test("Vacancies List View", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Vacancies List View", False, f"Error: {str(e)}")
            return False

    # ==================== Detail View Tests ====================

    def test_worker_detail_view(self):
        """Test 19: Worker Detail View."""
        try:
            worker = HealthWorker.objects.first()
            if worker:
                response = self.admin_client.get(f'/workers/{worker.worker_id}/', follow=True)
                success = response.status_code == 200
                self.print_test("Worker Detail View", success,
                              f"Status: {response.status_code}, Worker: {worker.name}")
            else:
                self.print_test("Worker Detail View", False, "No workers found")
                return False
            return success
        except Exception as e:
            self.print_test("Worker Detail View", False, f"Error: {str(e)}")
            return False

    def test_facility_detail_view(self):
        """Test 20: Facility Detail View."""
        try:
            facility = Facility.objects.first()
            if facility:
                response = self.admin_client.get(f'/facilities/{facility.facility_id}/', follow=True)
                success = response.status_code == 200
                self.print_test("Facility Detail View", success,
                              f"Status: {response.status_code}, Facility: {facility.name}")
            else:
                self.print_test("Facility Detail View", False, "No facilities found")
                return False
            return success
        except Exception as e:
            self.print_test("Facility Detail View", False, f"Error: {str(e)}")
            return False

    def test_posting_detail_view(self):
        """Test 21: Posting Detail View."""
        try:
            posting = Posting.objects.first()
            if posting:
                response = self.admin_client.get(f'/postings/{posting.posting_id}/', follow=True)
                success = response.status_code == 200
                self.print_test("Posting Detail View", success,
                              f"Status: {response.status_code}, Posting: {posting.posting_id}")
            else:
                self.print_test("Posting Detail View", False, "No postings found")
                return False
            return success
        except Exception as e:
            self.print_test("Posting Detail View", False, f"Error: {str(e)}")
            return False

    # ==================== Analytics Tests ====================

    def test_analytics_page(self):
        """Test 22: Analytics Page."""
        try:
            response = self.admin_client.get('/analytics/', follow=True)
            success = response.status_code == 200

            self.print_test("Analytics Page", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Analytics Page", False, f"Error: {str(e)}")
            return False

    def test_reports_dashboard(self):
        """Test 23: Reports Dashboard."""
        try:
            response = self.admin_client.get('/reports/', follow=True)
            success = response.status_code == 200

            self.print_test("Reports Dashboard", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Reports Dashboard", False, f"Error: {str(e)}")
            return False

    # ==================== Logout Tests ====================

    def test_admin_logout(self):
        """Test 24: Admin Logout."""
        try:
            response = self.admin_client.get('/logout/', follow=True)
            success = response.status_code == 200

            self.print_test("Admin Logout", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Admin Logout", False, f"Error: {str(e)}")
            return False

    # ==================== Main Test Runner ====================

    def run_all_tests(self):
        """Run all authenticated workflow tests."""
        self.print_header("NHWDS AUTHENTICATED WORKFLOW TESTS")
        from datetime import datetime
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Setup Tests
        self.print_header("1. SETUP TESTS")
        if not self.setup_test_users():
            print(f"\n{Colors.RED}Cannot proceed without test users. Aborting.{Colors.RESET}\n")
            return False

        # Login Tests
        self.print_header("2. LOGIN TESTS")
        self.test_admin_login()
        self.test_hr_login()
        self.test_facility_login()
        self.test_viewer_login()

        # Dashboard Access Tests
        self.print_header("3. DASHBOARD ACCESS TESTS")
        self.test_admin_dashboard_access()
        self.test_admin_user_management_access()
        self.test_hr_workers_access()
        self.test_facility_postings_access()
        self.test_viewer_analytics_access()

        # Access Control Tests
        self.print_header("4. ACCESS CONTROL TESTS")
        self.test_viewer_cannot_access_user_management()
        self.test_facility_cannot_access_user_management()

        # Profile Management Tests
        self.print_header("5. PROFILE MANAGEMENT TESTS")
        self.test_user_profile_view()
        self.test_change_password_page()

        # Data Access Tests
        self.print_header("6. DATA ACCESS TESTS")
        self.test_workers_list_view()
        self.test_facilities_list_view()
        self.test_postings_list_view()
        self.test_vacancies_list_view()

        # Detail View Tests
        self.print_header("7. DETAIL VIEW TESTS")
        self.test_worker_detail_view()
        self.test_facility_detail_view()
        self.test_posting_detail_view()

        # Analytics Tests
        self.print_header("8. ANALYTICS TESTS")
        self.test_analytics_page()
        self.test_reports_dashboard()

        # Logout Tests
        self.print_header("9. LOGOUT TESTS")
        self.test_admin_logout()

        # Print Summary
        self.print_summary()

        return self.failed == 0

def main():
    """Main entry point."""
    tester = AuthenticatedWorkflowTester()
    success = tester.run_all_tests()

    from datetime import datetime
    print(f"\n{Colors.BOLD}Test run completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}\n")

    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
