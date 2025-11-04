"""
Test script to validate all main NHWDS endpoints.
This script will attempt to access each endpoint and report any errors.
"""

import os
import sys
import django

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nhwds_project.settings')
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from nhwds.models import UserProfile

def test_endpoints():
    """Test all main endpoints."""
    client = Client()

    # Test public endpoints first
    public_endpoints = [
        ('/', 'Landing Page'),
        ('/login/', 'Login Page'),
    ]

    print("=" * 60)
    print("Testing Public Endpoints")
    print("=" * 60)

    for url, name in public_endpoints:
        try:
            response = client.get(url)
            status = "✅ Working" if response.status_code in [200, 302] else f"❌ Error ({response.status_code})"
            print(f"{url} - {status} - {name}")
        except Exception as e:
            print(f"{url} - ❌ Exception: {str(e)[:50]}")

    # Create or get a test user
    print("\n" + "=" * 60)
    print("Setting up test user...")
    print("=" * 60)

    try:
        user = User.objects.filter(username='testuser').first()
        if not user:
            user = User.objects.create_user(
                username='testuser',
                password='testpass123',
                email='test@example.com'
            )
            # Create profile
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': 'ADMIN',
                    'province': 'Harare',
                    'phone_number': '0771234567'
                }
            )
            print(f"Created test user: {user.username}")
        else:
            print(f"Using existing test user: {user.username}")
    except Exception as e:
        print(f"❌ Error creating test user: {e}")
        return

    # Login
    logged_in = client.login(username='testuser', password='testpass123')
    if logged_in:
        print("✅ Successfully logged in")
    else:
        print("❌ Failed to login")
        return

    # Test protected endpoints
    protected_endpoints = [
        ('/dashboard/', 'Dashboard'),
        ('/workers/', 'Workers List'),
        ('/facilities/', 'Facilities List'),
        ('/vacancies/', 'Vacancies List'),
        ('/postings/', 'Postings List'),
        ('/incentives/', 'Incentives List'),
        ('/analytics/', 'Analytics Dashboard'),
        ('/reports/', 'Reports Dashboard'),
        ('/audit/', 'Audit Trail'),
        ('/matching/', 'Matching Engine'),
    ]

    print("\n" + "=" * 60)
    print("Testing Protected Endpoints")
    print("=" * 60)

    for url, name in protected_endpoints:
        try:
            response = client.get(url)
            if response.status_code == 200:
                print(f"{url} - ✅ Working - {name}")
            elif response.status_code == 302:
                print(f"{url} - ⚠️ Redirect - {name}")
            elif response.status_code == 403:
                print(f"{url} - ⚠️ Forbidden - {name}")
            elif response.status_code == 404:
                print(f"{url} - ❌ Not Found - {name}")
            else:
                print(f"{url} - ❌ Error ({response.status_code}) - {name}")
        except Exception as e:
            print(f"{url} - ❌ Exception: {str(e)[:80]}")

    print("\n" + "=" * 60)
    print("Testing Complete!")
    print("=" * 60)

if __name__ == '__main__':
    test_endpoints()
