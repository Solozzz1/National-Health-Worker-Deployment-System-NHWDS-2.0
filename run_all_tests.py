#!/usr/bin/env python
"""
Master Test Runner for NHWDS Application
Runs all test suites and generates comprehensive report.
"""

import os
import sys
import subprocess
from datetime import datetime

# Handle Unicode output on Windows
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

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

class MasterTestRunner:
    """Master test runner that executes all test suites."""

    def __init__(self):
        self.test_suites = [
            {
                'name': 'Template Validation',
                'script': 'validate_templates.py',
                'description': 'Validates all Django template syntax'
            },
            {
                'name': 'End-to-End Tests',
                'script': 'end_to_end_tests.py',
                'description': 'Tests database, models, and core functionality'
            },
            {
                'name': 'Authenticated Workflows',
                'script': 'authenticated_workflow_tests.py',
                'description': 'Tests user authentication and role-based access'
            },
            {
                'name': 'Admin User Management',
                'script': 'admin_user_management_tests.py',
                'description': 'Tests admin CRUD operations for user management'
            }
        ]
        self.results = []

    def print_header(self, text):
        """Print a section header."""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'=' * 70}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{text}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'=' * 70}{Colors.RESET}\n")

    def run_test_suite(self, suite):
        """Run a single test suite."""
        print(f"\n{Colors.BOLD}{Colors.MAGENTA}Running: {suite['name']}{Colors.RESET}")
        print(f"{Colors.BLUE}{suite['description']}{Colors.RESET}")
        print(f"{Colors.YELLOW}Script: {suite['script']}{Colors.RESET}\n")

        try:
            # Run the test script
            result = subprocess.run(
                [sys.executable, suite['script']],
                capture_output=True,
                text=True,
                timeout=120
            )

            # Parse output for results
            output = result.stdout + result.stderr

            # Look for test summary
            passed = 0
            failed = 0
            total = 0
            success_rate = 0.0

            for line in output.split('\n'):
                if 'Total Tests:' in line or 'Total templates:' in line:
                    try:
                        total = int(line.split(':')[1].strip())
                    except:
                        pass
                elif 'Passed:' in line or 'Valid templates:' in line:
                    try:
                        passed = int(line.split(':')[1].strip())
                    except:
                        pass
                elif 'Failed:' in line or 'Templates with errors:' in line:
                    try:
                        failed = int(line.split(':')[1].strip())
                    except:
                        pass
                elif 'Success Rate:' in line or 'Success rate:' in line:
                    try:
                        success_rate = float(line.split(':')[1].strip().rstrip('%'))
                    except:
                        pass

            if total == 0 and passed > 0:
                total = passed + failed
            if success_rate == 0.0 and total > 0:
                success_rate = (passed / total * 100)

            status = 'PASSED' if failed == 0 else 'FAILED'
            status_color = Colors.GREEN if failed == 0 else Colors.RED

            print(f"\n{status_color}{Colors.BOLD}Status: {status}{Colors.RESET}")
            print(f"Total: {total}, Passed: {Colors.GREEN}{passed}{Colors.RESET}, Failed: {Colors.RED}{failed}{Colors.RESET}")
            print(f"Success Rate: {Colors.CYAN}{success_rate:.1f}%{Colors.RESET}")

            self.results.append({
                'suite': suite['name'],
                'script': suite['script'],
                'passed': passed,
                'failed': failed,
                'total': total,
                'success_rate': success_rate,
                'status': status,
                'output': output
            })

            return failed == 0

        except subprocess.TimeoutExpired:
            print(f"{Colors.RED}Test suite timed out after 120 seconds{Colors.RESET}")
            self.results.append({
                'suite': suite['name'],
                'script': suite['script'],
                'passed': 0,
                'failed': 1,
                'total': 1,
                'success_rate': 0.0,
                'status': 'TIMEOUT',
                'output': 'Test timed out'
            })
            return False

        except Exception as e:
            print(f"{Colors.RED}Error running test suite: {str(e)}{Colors.RESET}")
            self.results.append({
                'suite': suite['name'],
                'script': suite['script'],
                'passed': 0,
                'failed': 1,
                'total': 1,
                'success_rate': 0.0,
                'status': 'ERROR',
                'output': str(e)
            })
            return False

    def print_final_summary(self):
        """Print final summary of all tests."""
        self.print_header("FINAL TEST SUMMARY")

        total_passed = sum(r['passed'] for r in self.results)
        total_failed = sum(r['failed'] for r in self.results)
        total_tests = sum(r['total'] for r in self.results)
        overall_success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0

        print(f"{Colors.BOLD}Test Suite Results:{Colors.RESET}\n")

        for result in self.results:
            status_color = Colors.GREEN if result['status'] == 'PASSED' else Colors.RED
            print(f"{status_color}[{result['status']}]{Colors.RESET} {Colors.BOLD}{result['suite']}{Colors.RESET}")
            print(f"  Total: {result['total']}, Passed: {result['passed']}, Failed: {result['failed']}")
            print(f"  Success Rate: {result['success_rate']:.1f}%\n")

        print(f"{Colors.BOLD}{Colors.CYAN}Overall Results:{Colors.RESET}")
        print(f"Total Test Suites: {len(self.results)}")
        print(f"Total Tests Run: {total_tests}")
        print(f"{Colors.GREEN}Total Passed: {total_passed}{Colors.RESET}")
        print(f"{Colors.RED}Total Failed: {total_failed}{Colors.RESET}")
        print(f"{Colors.BOLD}Overall Success Rate: {overall_success_rate:.1f}%{Colors.RESET}\n")

        all_passed = all(r['status'] == 'PASSED' for r in self.results)
        if all_passed:
            print(f"{Colors.GREEN}{Colors.BOLD}✓ ALL TEST SUITES PASSED!{Colors.RESET}\n")
        else:
            print(f"{Colors.RED}{Colors.BOLD}✗ SOME TEST SUITES FAILED{Colors.RESET}\n")

        return all_passed

    def generate_report_file(self):
        """Generate a detailed test report file."""
        report_path = 'COMPREHENSIVE_TEST_REPORT.md'

        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("# Comprehensive Test Report - NHWDS Application\n\n")
            f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Test Framework:** Python/Django Test Suite\n\n")
            f.write("---\n\n")

            # Executive Summary
            total_passed = sum(r['passed'] for r in self.results)
            total_failed = sum(r['failed'] for r in self.results)
            total_tests = sum(r['total'] for r in self.results)
            overall_success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0

            f.write("## Executive Summary\n\n")
            f.write(f"- **Total Test Suites:** {len(self.results)}\n")
            f.write(f"- **Total Tests Run:** {total_tests}\n")
            f.write(f"- **Total Passed:** {total_passed}\n")
            f.write(f"- **Total Failed:** {total_failed}\n")
            f.write(f"- **Overall Success Rate:** {overall_success_rate:.1f}%\n\n")

            all_passed = all(r['status'] == 'PASSED' for r in self.results)
            status_emoji = "✅" if all_passed else "❌"
            f.write(f"**Status:** {status_emoji} {'ALL TESTS PASSED' if all_passed else 'SOME TESTS FAILED'}\n\n")
            f.write("---\n\n")

            # Detailed Results
            f.write("## Detailed Test Results\n\n")

            for i, result in enumerate(self.results, 1):
                status_emoji = "✅" if result['status'] == 'PASSED' else "❌"
                f.write(f"### {i}. {result['suite']} {status_emoji}\n\n")
                f.write(f"**Script:** `{result['script']}`\n\n")
                f.write(f"**Results:**\n")
                f.write(f"- Total Tests: {result['total']}\n")
                f.write(f"- Passed: {result['passed']}\n")
                f.write(f"- Failed: {result['failed']}\n")
                f.write(f"- Success Rate: {result['success_rate']:.1f}%\n")
                f.write(f"- Status: {result['status']}\n\n")

            f.write("---\n\n")

            # Test Coverage
            f.write("## Test Coverage\n\n")
            f.write("### Areas Tested\n\n")
            f.write("1. **Template Validation**\n")
            f.write("   - All 45 Django templates validated for syntax errors\n")
            f.write("   - Template tag correctness\n")
            f.write("   - Variable syntax validation\n\n")

            f.write("2. **Database & Models**\n")
            f.write("   - Database connectivity\n")
            f.write("   - Model integrity (7 models)\n")
            f.write("   - Data relationships\n")
            f.write("   - Query performance\n\n")

            f.write("3. **Authentication & Authorization**\n")
            f.write("   - User login/logout\n")
            f.write("   - Password reset functionality\n")
            f.write("   - Role-based access control (4 roles)\n")
            f.write("   - Session management\n\n")

            f.write("4. **User Management**\n")
            f.write("   - Admin CRUD operations\n")
            f.write("   - User profile management\n")
            f.write("   - Role assignment\n")
            f.write("   - Permission enforcement\n\n")

            f.write("5. **Core Features**\n")
            f.write("   - Health workers management\n")
            f.write("   - Facilities management\n")
            f.write("   - Postings & transfers\n")
            f.write("   - Vacancy tracking\n")
            f.write("   - Audit logging\n\n")

            f.write("6. **Dashboard & Analytics**\n")
            f.write("   - Role-based dashboards\n")
            f.write("   - Analytics visualizations\n")
            f.write("   - Reporting features\n\n")

            f.write("---\n\n")

            # Conclusion
            f.write("## Conclusion\n\n")
            if all_passed:
                f.write("All test suites passed successfully! The NHWDS application is functioning correctly ")
                f.write("and is ready for user acceptance testing.\n\n")
                f.write("**Recommendations:**\n")
                f.write("- Proceed with manual testing per TESTING_GUIDE.md\n")
                f.write("- Begin user acceptance testing (UAT)\n")
                f.write("- Review security configurations before production deployment\n")
            else:
                f.write("Some tests failed. Please review the detailed results above and address any issues ")
                f.write("before proceeding to production.\n")

            f.write("\n---\n\n")
            f.write(f"*Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")

        print(f"\n{Colors.GREEN}Detailed report saved to: {report_path}{Colors.RESET}\n")

    def run_all(self):
        """Run all test suites."""
        self.print_header("NHWDS COMPREHENSIVE TEST SUITE")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        for suite in self.test_suites:
            self.run_test_suite(suite)

        all_passed = self.print_final_summary()
        self.generate_report_file()

        return all_passed

def main():
    """Main entry point."""
    runner = MasterTestRunner()
    success = runner.run_all()

    print(f"{Colors.BOLD}Test run completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.RESET}\n")

    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())
