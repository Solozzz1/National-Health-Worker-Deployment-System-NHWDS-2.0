"""
Management command to create sample test accounts for all user roles.
Usage: python manage.py create_test_users
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from nhwds.models import UserProfile
from django.db import transaction


class Command(BaseCommand):
    help = 'Creates sample test accounts for all user roles'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('='*70))
        self.stdout.write(self.style.SUCCESS('Creating Sample Test Accounts for NHWDS'))
        self.stdout.write(self.style.SUCCESS('='*70))
        
        test_users = [
            {
                'username': 'admin_test',
                'email': 'admin@nhwds.test',
                'password': 'Admin@2025',
                'first_name': 'Admin',
                'last_name': 'User',
                'role': 'ADMIN',
                'province': None,
                'district': None,
                'phone': '+263771234001'
            },
            {
                'username': 'hr_harare',
                'email': 'hr.harare@nhwds.test',
                'password': 'HR@2025',
                'first_name': 'HR Officer',
                'last_name': 'Harare',
                'role': 'HR_OFFICER',
                'province': 'Harare',
                'district': 'Harare District',
                'phone': '+263771234002'
            },
            {
                'username': 'hr_bulawayo',
                'email': 'hr.bulawayo@nhwds.test',
                'password': 'HR@2025',
                'first_name': 'HR Officer',
                'last_name': 'Bulawayo',
                'role': 'HR_OFFICER',
                'province': 'Bulawayo',
                'district': None,
                'phone': '+263771234003'
            },
            {
                'username': 'manager_harare',
                'email': 'manager.harare@nhwds.test',
                'password': 'Manager@2025',
                'first_name': 'Facility Manager',
                'last_name': 'Harare',
                'role': 'FACILITY_MANAGER',
                'province': 'Harare',
                'district': None,
                'phone': '+263771234004'
            },
            {
                'username': 'viewer_test',
                'email': 'viewer@nhwds.test',
                'password': 'Viewer@2025',
                'first_name': 'System',
                'last_name': 'Viewer',
                'role': 'VIEWER',
                'province': None,
                'district': None,
                'phone': '+263771234005'
            }
        ]
        
        created_count = 0
        updated_count = 0
        
        for user_data in test_users:
            try:
                with transaction.atomic():
                    # Check if user exists
                    user, created = User.objects.get_or_create(
                        username=user_data['username'],
                        defaults={
                            'email': user_data['email'],
                            'first_name': user_data['first_name'],
                            'last_name': user_data['last_name'],
                        }
                    )
                    
                    if created:
                        # Set password for new user
                        user.set_password(user_data['password'])
                        user.save()
                        created_count += 1
                        self.stdout.write(
                            self.style.SUCCESS(f'✅ Created user: {user.username}')
                        )
                    else:
                        # Update existing user password
                        user.set_password(user_data['password'])
                        user.email = user_data['email']
                        user.first_name = user_data['first_name']
                        user.last_name = user_data['last_name']
                        user.save()
                        updated_count += 1
                        self.stdout.write(
                            self.style.WARNING(f'⚠️  Updated existing user: {user.username}')
                        )
                    
                    # Get or update profile
                    profile = user.profile
                    profile.role = user_data['role']
                    profile.province = user_data['province']
                    profile.district = user_data['district']
                    profile.phone_number = user_data['phone']
                    profile.save()
                    
                    # Display credentials
                    self.stdout.write(f'   Username: {user.username}')
                    self.stdout.write(f'   Password: {user_data["password"]}')
                    self.stdout.write(f'   Role: {user_data["role"]}')
                    if user_data['province']:
                        self.stdout.write(f'   Province: {user_data["province"]}')
                    if user_data['district']:
                        self.stdout.write(f'   District: {user_data["district"]}')
                    self.stdout.write('')
                    
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'❌ Error creating {user_data["username"]}: {str(e)}')
                )
        
        self.stdout.write(self.style.SUCCESS('='*70))
        self.stdout.write(self.style.SUCCESS(f'Summary:'))
        self.stdout.write(self.style.SUCCESS(f'  New users created: {created_count}'))
        self.stdout.write(self.style.SUCCESS(f'  Existing users updated: {updated_count}'))
        self.stdout.write(self.style.SUCCESS(f'  Total users: {created_count + updated_count}'))
        self.stdout.write(self.style.SUCCESS('='*70))
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('📝 Test Account Credentials:'))
        self.stdout.write(self.style.SUCCESS('='*70))
        self.stdout.write('')
        
        # Display summary table
        self.stdout.write(self.style.SUCCESS('ADMIN (Full System Access):'))
        self.stdout.write('  Username: admin_test')
        self.stdout.write('  Password: Admin@2025')
        self.stdout.write('  Access: All provinces, all operations')
        self.stdout.write('')
        
        self.stdout.write(self.style.SUCCESS('HR OFFICER - Harare (Province Management):'))
        self.stdout.write('  Username: hr_harare')
        self.stdout.write('  Password: HR@2025')
        self.stdout.write('  Access: Harare province only, can create/update')
        self.stdout.write('')
        
        self.stdout.write(self.style.SUCCESS('HR OFFICER - Bulawayo (Province Management):'))
        self.stdout.write('  Username: hr_bulawayo')
        self.stdout.write('  Password: HR@2025')
        self.stdout.write('  Access: Bulawayo province only, can create/update')
        self.stdout.write('')
        
        self.stdout.write(self.style.SUCCESS('FACILITY MANAGER - Harare (Read-Only):'))
        self.stdout.write('  Username: manager_harare')
        self.stdout.write('  Password: Manager@2025')
        self.stdout.write('  Access: Harare province only, read-only')
        self.stdout.write('')
        
        self.stdout.write(self.style.SUCCESS('VIEWER (System-Wide Read-Only):'))
        self.stdout.write('  Username: viewer_test')
        self.stdout.write('  Password: Viewer@2025')
        self.stdout.write('  Access: All provinces, read-only, reports & analytics')
        self.stdout.write('')
        
        self.stdout.write(self.style.SUCCESS('='*70))
        self.stdout.write(self.style.SUCCESS('✅ Test accounts ready! Login at: http://127.0.0.1:8001/login/'))
        self.stdout.write(self.style.SUCCESS('='*70))

