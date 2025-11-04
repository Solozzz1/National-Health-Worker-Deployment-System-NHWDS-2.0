#!/usr/bin/env python
import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nhwds_project.settings')
django.setup()

from django.urls import get_resolver
from django.conf import settings

print("Django Settings:")
print(f"ROOT_URLCONF: {settings.ROOT_URLCONF}")
print(f"DEBUG: {settings.DEBUG}")
print()

print("URL Resolver:")
resolver = get_resolver()
print(f"URL patterns: {len(resolver.url_patterns)}")

for pattern in resolver.url_patterns:
    print(f"  {pattern}")
    
print()
print("Testing URL resolution:")
try:
    from django.urls import reverse
    home_url = reverse('home')
    print(f"Home URL: {home_url}")
except Exception as e:
    print(f"Error resolving home URL: {e}")

try:
    login_url = reverse('login')
    print(f"Login URL: {login_url}")
except Exception as e:
    print(f"Error resolving login URL: {e}")
