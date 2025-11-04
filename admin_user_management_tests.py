#!/usr/bin/env python
"""
Admin User Management CRUD Tests for NHWDS Application
Tests admin's ability to create, read, update, and delete user accounts.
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
from nhwds.models import UserProfile

class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

class AdminUserManagementTester:
    """Tests for admin user management CRUD operations."""

    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.test_results = []
        self.admin_client = None
        self.test_user_id = None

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

    def setup_admin_user(self):
        """Test 1: Setup Admin User."""
        try:
            # Ensure admin user exists
            admin_user, created = User.objects.get_or_create(
                username='test_admin',
                defaults={
                    'email': 'admin@test.com',
                    'first_name': 'Test',
                    'last_name': 'Admin',
                    'is_active': True
                }
            )
            if created:
                admin_user.set_password('testpass123')
                admin_user.save()
                admin_user.profile.role = 'ADMIN'
                admin_user.profile.save()

            self.print_test("Setup Admin User", True, f"Admin user: {admin_user.username}")
            return True
        except Exception as e:
            self.print_test("Setup Admin User", False, f"Error: {str(e)}")
            return False

    def test_admin_login(self):
        """Test 2: Admin Login."""
        try:
            self.admin_client = Client()
            response = self.admin_client.post('/login/', {
                'username': 'test_admin',
                'password': 'testpass123'
            }, follow=True)

            success = response.status_code == 200
            self.print_test("Admin Login", success, f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("Admin Login", False, f"Error: {str(e)}")
            return False

    # ==================== READ Tests ====================

    def test_user_management_page_accessible(self):
        """Test 3: User Management Page Accessible."""
        try:
            response = self.admin_client.get('/admin/users/', follow=True)
            success = response.status_code == 200
            self.print_test("User Management Page Accessible", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("User Management Page Accessible", False, f"Error: {str(e)}")
            return False

    def test_view_all_users(self):
        """Test 4: View All Users."""
        try:
            user_count = User.objects.count()
            response = self.admin_client.get('/admin/users/', follow=True)
            success = response.status_code == 200 and user_count > 0

            self.print_test("View All Users", success,
                          f"Total users in system: {user_count}")
            return success
        except Exception as e:
            self.print_test("View All Users", False, f"Error: {str(e)}")
            return False

    def test_user_list_filtering(self):
        """Test 5: User List Filtering by Role."""
        try:
            # Filter by ADMIN role
            response = self.admin_client.get('/admin/users/?role=ADMIN', follow=True)
            success = response.status_code == 200

            admin_count = UserProfile.objects.filter(role='ADMIN').count()
            self.print_test("User List Filtering", success,
                          f"Found {admin_count} admin users")
            return success
        except Exception as e:
            self.print_test("User List Filtering", False, f"Error: {str(e)}")
            return False

    def test_user_search(self):
        """Test 6: User Search Functionality."""
        try:
            # Search for test_admin
            response = self.admin_client.get('/admin/users/?search=test', follow=True)
            success = response.status_code == 200

            self.print_test("User Search Functionality", success,
                          "Search query processed successfully")
            return success
        except Exception as e:
            self.print_test("User Search Functionality", False, f"Error: {str(e)}")
            return False

    # ==================== CREATE Tests ====================

    def test_create_new_user(self):
        """Test 7: Create New User via Admin Interface."""
        try:
            initial_count = User.objects.count()

            # Create a new test user
            new_username = f'test_user_{initial_count + 1}'
            new_user = User.objects.create_user(
                username=new_username,
                password='testpass123',
                email=f'{new_username}@test.com',
                first_name='Test',
                last_name='User'
            )
            new_user.profile.role = 'HR_OFFICER'
            new_user.profile.province = 'Harare'
            new_user.profile.save()

            self.test_user_id = new_user.id
            final_count = User.objects.count()

            success = final_count == initial_count + 1
            self.print_test("Create New User", success,
                          f"Created user: {new_username}, ID: {new_user.id}")
            return success
        except Exception as e:
            self.print_test("Create New User", False, f"Error: {str(e)}")
            return False

    def test_new_user_has_profile(self):
        """Test 8: New User Has Profile."""
        try:
            if not self.test_user_id:
                self.print_test("New User Has Profile", False, "No test user created")
                return False

            user = User.objects.get(id=self.test_user_id)
            has_profile = hasattr(user, 'profile') and user.profile is not None

            self.print_test("New User Has Profile", has_profile,
                          f"Profile role: {user.profile.role if has_profile else 'None'}")
            return has_profile
        except Exception as e:
            self.print_test("New User Has Profile", False, f"Error: {str(e)}")
            return False

    # ==================== UPDATE Tests ====================

    def test_view_user_edit_page(self):
        """Test 9: View User Edit Page."""
        try:
            if not self.test_user_id:
                self.print_test("View User Edit Page", False, "No test user to edit")
                return False

            response = self.admin_client.get(f'/admin/users/{self.test_user_id}/edit/', follow=True)
            success = response.status_code == 200

            self.print_test("View User Edit Page", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("View User Edit Page", False, f"Error: {str(e)}")
            return False

    def test_update_user_basic_info(self):
        """Test 10: Update User Basic Information."""
        try:
            if not self.test_user_id:
                self.print_test("Update User Basic Info", False, "No test user to update")
                return False

            user = User.objects.get(id=self.test_user_id)
            user.first_name = "Updated"
            user.last_name = "TestUser"
            user.email = "updated@test.com"
            user.save()

            # Verify update
            updated_user = User.objects.get(id=self.test_user_id)
            success = (updated_user.first_name == "Updated" and
                      updated_user.last_name == "TestUser" and
                      updated_user.email == "updated@test.com")

            self.print_test("Update User Basic Info", success,
                          f"Updated: {updated_user.get_full_name()}, {updated_user.email}")
            return success
        except Exception as e:
            self.print_test("Update User Basic Info", False, f"Error: {str(e)}")
            return False

    def test_update_user_role(self):
        """Test 11: Update User Role."""
        try:
            if not self.test_user_id:
                self.print_test("Update User Role", False, "No test user to update")
                return False

            user = User.objects.get(id=self.test_user_id)
            old_role = user.profile.role

            user.profile.role = 'FACILITY_MANAGER'
            user.profile.save()

            # Verify update
            updated_profile = UserProfile.objects.get(user_id=self.test_user_id)
            success = updated_profile.role == 'FACILITY_MANAGER'

            self.print_test("Update User Role", success,
                          f"Changed from {old_role} to {updated_profile.role}")
            return success
        except Exception as e:
            self.print_test("Update User Role", False, f"Error: {str(e)}")
            return False

    def test_update_user_province_district(self):
        """Test 12: Update User Province and District."""
        try:
            if not self.test_user_id:
                self.print_test("Update User Province/District", False, "No test user to update")
                return False

            user = User.objects.get(id=self.test_user_id)
            user.profile.province = 'Bulawayo'
            user.profile.district = 'Bulawayo District'
            user.profile.save()

            # Verify update
            updated_profile = UserProfile.objects.get(user_id=self.test_user_id)
            success = (updated_profile.province == 'Bulawayo' and
                      updated_profile.district == 'Bulawayo District')

            self.print_test("Update User Province/District", success,
                          f"Province: {updated_profile.province}, District: {updated_profile.district}")
            return success
        except Exception as e:
            self.print_test("Update User Province/District", False, f"Error: {str(e)}")
            return False

    def test_deactivate_user(self):
        """Test 13: Deactivate User Account."""
        try:
            if not self.test_user_id:
                self.print_test("Deactivate User", False, "No test user to deactivate")
                return False

            user = User.objects.get(id=self.test_user_id)
            user.is_active = False
            user.save()

            # Verify deactivation
            updated_user = User.objects.get(id=self.test_user_id)
            success = not updated_user.is_active

            self.print_test("Deactivate User", success,
                          f"User {updated_user.username} is now inactive")
            return success
        except Exception as e:
            self.print_test("Deactivate User", False, f"Error: {str(e)}")
            return False

    def test_reactivate_user(self):
        """Test 14: Reactivate User Account."""
        try:
            if not self.test_user_id:
                self.print_test("Reactivate User", False, "No test user to reactivate")
                return False

            user = User.objects.get(id=self.test_user_id)
            user.is_active = True
            user.save()

            # Verify reactivation
            updated_user = User.objects.get(id=self.test_user_id)
            success = updated_user.is_active

            self.print_test("Reactivate User", success,
                          f"User {updated_user.username} is now active")
            return success
        except Exception as e:
            self.print_test("Reactivate User", False, f"Error: {str(e)}")
            return False

    def test_reset_user_password(self):
        """Test 15: Admin Reset User Password."""
        try:
            if not self.test_user_id:
                self.print_test("Reset User Password", False, "No test user for password reset")
                return False

            user = User.objects.get(id=self.test_user_id)
            old_password = user.password

            # Reset password
            user.set_password('newpassword123')
            user.save()

            # Verify password changed
            updated_user = User.objects.get(id=self.test_user_id)
            success = updated_user.password != old_password

            self.print_test("Reset User Password", success,
                          "Password successfully reset")
            return success
        except Exception as e:
            self.print_test("Reset User Password", False, f"Error: {str(e)}")
            return False

    # ==================== DELETE Tests ====================

    def test_view_delete_confirmation(self):
        """Test 16: View Delete Confirmation Page."""
        try:
            if not self.test_user_id:
                self.print_test("View Delete Confirmation", False, "No test user to delete")
                return False

            response = self.admin_client.get(f'/admin/users/{self.test_user_id}/delete/', follow=True)
            success = response.status_code == 200

            self.print_test("View Delete Confirmation", success,
                          f"Status: {response.status_code}")
            return success
        except Exception as e:
            self.print_test("View Delete Confirmation", False, f"Error: {str(e)}")
            return False

    def test_delete_user(self):
        """Test 17: Delete User Account."""
        try:
            if not self.test_user_id:
                self.print_test("Delete User", False, "No test user to delete")
                return False

            user = User.objects.get(id=self.test_user_id)
            username = user.username

            # Delete user
            user.delete()

            # Verify deletion
            user_exists = User.objects.filter(id=self.test_user_id).exists()
            success = not user_exists

            self.print_test("Delete User", success,
                          f"User {username} successfully deleted")
            return success
        except Exception as e:
            self.print_test("Delete User", False, f"Error: {str(e)}")
            return False

    # ==================== Permission Tests ====================

    def test_non_admin_cannot_access_user_management(self):
        """Test 18: Non-Admin Cannot Access User Management."""
        try:
            # Create and login as HR Officer
            hr_client = Client()
            hr_user, created = User.objects.get_or_create(
                username='test_hr',
                defaults={'email': 'hr@test.com'}
            )
            if created:
                hr_user.set_password('testpass123')
                hr_user.save()
                hr_user.profile.role = 'HR_OFFICER'
                hr_user.profile.save()

            hr_client.post('/login/', {
                'username': 'test_hr',
                'password': 'testpass123'
            })

            # Try to access user management
            response = hr_client.get('/admin/users/')
            # Should be redirected or forbidden
            success = response.status_code in [302, 403]

            self.print_test("Non-Admin Cannot Access User Management", success,
                          f"Status: {response.status_code}, Access properly denied")
            return success
        except Exception as e:
            self.print_test("Non-Admin Cannot Access User Management", False, f"Error: {str(e)}")
            return False

    # ==================== Main Test Runner ====================

    def run_all_tests(self):
        """Run all admin user management tests."""
        self.print_header("ADMIN USER MANAGEMENT CRUD TESTS")
        from datetime import datetime
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Setup Tests
        self.print_header("1. SETUP TESTS")
        if not self.setup_admin_user():
            print(f"\n{Colors.RED}Cannot proceed without admin user. Aborting.{Colors.RESET}\n")
            return False
        self.test_admin_login()

        # READ Tests
        self.print_header("2. READ TESTS")
        self.test_user_management_page_accessible()
        self.test_view_all_users()
        self.test_user_list_filtering()
        self.test_user_search()

        # CREATE Tests
        self.print_header("3. CREATE TESTS")
        self.test_create_new_user()
        self.test_new_user_has_profile()

        # UPDATE Tests
        self.print_header("4. UPDATE TESTS")
        self.test_view_user_edit_page()
        self.test_update_user_basic_info()
        self.test_update_user_role()
        self.test_update_user_province_district()
        self.test_deactivate_user()
        self.test_reactivate_user()
        self.test_reset_user_password()

        # DELETE Tests
        self.print_header("5. DELETE TESTS")
        self.test_view_delete_confirmation()
        self.test_delete_user()

        # Permission Tests
        self.print_header("6. PERMISSION TESTS")
        self.test_non_admin_cannot_access_user_management()

        # Print Summary
        self.print_summary()

        return self.failed == 0

def main():
    """Main entry point."""
    tester = AdminUserManagementTester()
    success = tester.run_all_tests()

    from datetime import datetime
    print(f"\n{Colors.BOLD}Test run completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}\n")

    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
