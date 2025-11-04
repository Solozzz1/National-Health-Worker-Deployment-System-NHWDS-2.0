from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from nhwds.models import (
    HealthWorker, Facility, Vacancy, Posting,
    Incentive, UserProfile, AuditTrail
)
from datetime import datetime, timedelta
import random
from nhwds.utils.constants import PROVINCES
from django.utils import timezone


class Command(BaseCommand):
    help = 'Load sample HRH/NHWA-style data for testing and demonstration'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Loading sample data...'))

        # Clear existing data (but keep superusers)
        self.stdout.write('Clearing existing data...')
        AuditTrail.objects.all().delete()
        Incentive.objects.all().delete()
        Posting.objects.all().delete()
        Vacancy.objects.all().delete()
        HealthWorker.objects.all().delete()
        Facility.objects.all().delete()
        UserProfile.objects.all().delete()
        # Don't delete existing users, just create new ones if they don't exist

        # Create users
        self.stdout.write('Creating users...')
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@mohcc.gov.zw',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_superuser': True,
                'is_staff': True,
                'is_active': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
        UserProfile.objects.create(
            user=admin_user,
            role='ADMIN',
            province='Harare',
            phone_number='+263712345678'
        )

        hr_officer, created = User.objects.get_or_create(
            username='hr_officer',
            defaults={
                'email': 'hr@mohcc.gov.zw',
                'first_name': 'HR',
                'last_name': 'Officer',
                'is_staff': True,
                'is_active': True
            }
        )
        if created:
            hr_officer.set_password('hr123')
            hr_officer.save()
        UserProfile.objects.create(
            user=hr_officer,
            role='HR_OFFICER',
            province='Harare',
            district='Harare Central',
            phone_number='+263712345679'
        )

        # Zimbabwe provinces (canonical)
        provinces = PROVINCES

        # Create facilities
        self.stdout.write('Creating facilities...')
        facilities = []
        facility_types = ['HOSPITAL', 'CLINIC', 'HEALTH_CENTER', 'RURAL_HEALTH_CENTER', 'DISTRICT_HOSPITAL']
        
        for i, province in enumerate(provinces):
            # Create 3-5 facilities per province
            num_facilities = random.randint(3, 5)
            for j in range(num_facilities):
                facility_type = random.choice(facility_types)
                hardship = random.uniform(1.0, 9.5)
                if province in ['Matabeleland North', 'Matabeleland South', 'Midlands']:
                    hardship = random.uniform(6.0, 9.5)  # Higher hardship for rural provinces
                
                facility = Facility.objects.create(
                    facility_id=f'FAC{i:02d}{j:02d}',
                    name=f'{province} {facility_type.replace("_", " ").title()} {j+1}',
                    facility_type=facility_type,
                    province=province,
                    district=f'{province} District {(j % 3) + 1}',
                    address=f'{random.randint(1, 999)} Main Street, {province}',
                    hardship_index=round(hardship, 1),
                    workload_index=round(random.uniform(3.0, 9.0), 1),
                    total_staff_capacity=random.randint(10, 50),
                    current_staff_count=0  # Will be updated as workers are assigned
                )
                facilities.append(facility)

        self.stdout.write(f'Created {len(facilities)} facilities')

        # Create health workers
        self.stdout.write('Creating health workers...')
        workers = []
        qualifications = ['DOCTOR', 'NURSE', 'MIDWIFE', 'PHARMACIST', 'LAB_TECHNICIAN', 'RADIOGRAPHER']
        first_names = ['John', 'Mary', 'Peter', 'Sarah', 'David', 'Grace', 'James', 'Faith', 'Michael', 'Ruth']
        last_names = ['Moyo', 'Ncube', 'Dube', 'Sibanda', 'Mpofu', 'Ndlovu', 'Mutasa', 'Chikwanha', 'Gumbo', 'Zhou']
        
        for i in range(150):  # Create 150 workers
            qualification = random.choice(qualifications)
            province = random.choice(provinces)
            status = random.choice(['AVAILABLE', 'ASSIGNED', 'ON_LEAVE'])
            
            # Some workers assigned to facilities
            current_facility = None
            if status == 'ASSIGNED' and facilities:
                current_facility = random.choice(facilities)
                current_facility.current_staff_count += 1
                current_facility.save()
            
            worker = HealthWorker.objects.create(
                worker_id=f'HW{i:04d}',
                name=f'{random.choice(first_names)} {random.choice(last_names)}',
                qualification=qualification,
                specialization=f'{qualification} Specialist' if random.random() > 0.7 else '',
                current_facility=current_facility,
                status=status,
                province=province,
                district=f'{province} District {random.randint(1, 3)}',
                hardship_score=round(random.uniform(2.0, 9.0), 1),
                years_of_experience=random.randint(1, 25),
                email=f'worker{i}@mohcc.gov.zw',
                phone_number=f'+26377{random.randint(1000000, 9999999)}'
            )
            workers.append(worker)

        self.stdout.write(f'Created {len(workers)} health workers')

        # Create vacancies
        self.stdout.write('Creating vacancies...')
        vacancies = []
        for i in range(50):  # Create 50 vacancies
            facility = random.choice(facilities)
            qualification = random.choice(qualifications)
            
            vacancy = Vacancy.objects.create(
                vacancy_id=f'VAC{i:04d}',
                facility=facility,
                position_title=f'{qualification.replace("_", " ").title()} Position',
                required_qualification=qualification,
                status='OPEN',
                description=f'Seeking qualified {qualification.lower()} for {facility.name}'
            )
            vacancies.append(vacancy)

        self.stdout.write(f'Created {len(vacancies)} vacancies')

        # Create some postings
        self.stdout.write('Creating postings...')
        for i in range(20):
            available_worker = random.choice([w for w in workers if w.status == 'AVAILABLE'])
            facility = random.choice(facilities)
            status = random.choice(['REQUESTED', 'APPROVED', 'UNDER_REVIEW'])
            
            posting = Posting.objects.create(
                posting_id=f'POST{i:04d}',
                worker=available_worker,
                facility=facility,
                status=status,
                requested_by=hr_officer,
                matching_score=round(random.uniform(3.0, 9.5), 2),
                notes=f'Posting request for {available_worker.name}',
                expected_start_date=timezone.now().date() + timedelta(days=random.randint(7, 30))
            )
            
            if status == 'APPROVED':
                posting.approved_by = admin_user
                posting.date_approved = timezone.now()
                posting.save()

        self.stdout.write(f'Created 20 postings')

        # Create incentives
        self.stdout.write('Creating incentives...')
        incentive_types = ['FINANCIAL', 'HOUSING', 'TRANSPORT', 'EDUCATION', 'PROFESSIONAL_DEV']
        for i in range(30):
            worker = random.choice(workers)
            
            Incentive.objects.create(
                incentive_id=f'INC{i:04d}',
                worker=worker,
                incentive_type=random.choice(incentive_types),
                value=round(random.uniform(100.0, 1000.0), 2),
                description=f'Incentive for working in hard-to-reach area',
                is_active=random.choice([True, False])
            )

        self.stdout.write(f'Created 30 incentives')

        # Create some audit logs
        self.stdout.write('Creating audit trail entries...')
        for i in range(50):
            AuditTrail.objects.create(
                user=random.choice([admin_user, hr_officer]),
                action_type=random.choice(['CREATE', 'UPDATE', 'APPROVE', 'ASSIGN']),
                target_record=f'Sample record {i}',
                details=f'Sample audit log entry {i}',
                ip_address='127.0.0.1'
            )

        self.stdout.write(self.style.SUCCESS('Sample data loaded successfully!'))
        self.stdout.write(self.style.SUCCESS('\nLogin credentials:'))
        self.stdout.write(self.style.SUCCESS('  Admin: admin / admin123'))
        self.stdout.write(self.style.SUCCESS('  HR Officer: hr_officer / hr123'))
        self.stdout.write(f'\nCreated:')
        self.stdout.write(f'  - {len(facilities)} Facilities')
        self.stdout.write(f'  - {len(workers)} Health Workers')
        self.stdout.write(f'  - {len(vacancies)} Vacancies')
        self.stdout.write(f'  - 20 Postings')
        self.stdout.write(f'  - 30 Incentives')
        self.stdout.write(f'  - 50 Audit Trail Entries')

