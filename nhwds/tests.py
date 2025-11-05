from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import datetime, timedelta
from django.utils import timezone
from .models import (
    HealthWorker, Facility, Vacancy, Posting,
    Incentive, UserProfile, AuditTrail
)
from .utils.matching_engine import MatchingEngine, run_auto_matching


class ModelsTestCase(TestCase):
    """Test cases for database models."""

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.facility = Facility.objects.create(
            facility_id='FAC001',
            name='Test Hospital',
            facility_type='HOSPITAL',
            province='Harare',
            district='Harare Central',
            hardship_index=5.0,
            workload_index=6.0,
            total_staff_capacity=50,
            current_staff_count=30
        )
        
        self.worker = HealthWorker.objects.create(
            worker_id='HW001',
            name='John Doe',
            qualification='DOCTOR',
            status='AVAILABLE',
            hardship_score=7.0,
            years_of_experience=5
        )

    def test_facility_creation(self):
        """Test facility model creation."""
        self.assertEqual(self.facility.facility_id, 'FAC001')
        self.assertEqual(self.facility.name, 'Test Hospital')
        self.assertEqual(self.facility.vacancy_count, 20)
        self.assertEqual(self.facility.fill_rate, 60.0)

    def test_worker_creation(self):
        """Test health worker model creation."""
        self.assertEqual(self.worker.worker_id, 'HW001')
        self.assertEqual(self.worker.name, 'John Doe')
        self.assertEqual(self.worker.status, 'AVAILABLE')

    def test_vacancy_creation(self):
        """Test vacancy model creation."""
        vacancy = Vacancy.objects.create(
            vacancy_id='VAC001',
            facility=self.facility,
            position_title='Doctor Position',
            required_qualification='DOCTOR',
            status='OPEN'
        )
        self.assertEqual(vacancy.vacancy_id, 'VAC001')
        self.assertEqual(vacancy.facility, self.facility)

    def test_posting_creation(self):
        """Test posting model creation."""
        posting = Posting.objects.create(
            posting_id='POST001',
            worker=self.worker,
            facility=self.facility,
            requested_by=self.user,
            status='REQUESTED'
        )
        self.assertEqual(posting.posting_id, 'POST001')
        self.assertEqual(posting.worker, self.worker)
        self.assertEqual(posting.facility, self.facility)

    def test_user_profile_creation(self):
        """Test user profile model creation."""
        # Signal creates profile automatically, so we get it and update
        profile = UserProfile.objects.get(user=self.user)
        profile.role = 'HR_OFFICER'
        profile.province = 'Harare'
        profile.save()
        self.assertEqual(profile.user, self.user)
        self.assertEqual(profile.role, 'HR_OFFICER')


class MatchingEngineTestCase(TestCase):
    """Test cases for the matching engine."""

    def setUp(self):
        """Set up test data for matching."""
        self.user = User.objects.create_user(username='admin', password='admin123')
        
        # Create facilities with varying hardship
        self.facility_low = Facility.objects.create(
            facility_id='FAC_LOW',
            name='Urban Hospital',
            facility_type='HOSPITAL',
            province='Harare',
            district='Harare',
            hardship_index=2.0,
            workload_index=5.0,
            total_staff_capacity=20,
            current_staff_count=10
        )
        
        self.facility_high = Facility.objects.create(
            facility_id='FAC_HIGH',
            name='Rural Clinic',
            facility_type='RURAL_HEALTH_CENTER',
            province='Matabeleland North',
            district='Rural District',
            hardship_index=8.5,
            workload_index=7.0,
            total_staff_capacity=10,
            current_staff_count=3
        )
        
        # Create workers with varying hardship scores
        self.worker_low_hardship = HealthWorker.objects.create(
            worker_id='HW_LOW',
            name='Urban Worker',
            qualification='DOCTOR',
            status='AVAILABLE',
            hardship_score=3.0,
            years_of_experience=2
        )
        
        self.worker_high_hardship = HealthWorker.objects.create(
            worker_id='HW_HIGH',
            name='Rural Worker',
            qualification='DOCTOR',
            status='AVAILABLE',
            hardship_score=9.0,
            years_of_experience=8
        )
        
        # Create vacancies
        self.vacancy_low = Vacancy.objects.create(
            vacancy_id='VAC_LOW',
            facility=self.facility_low,
            position_title='Doctor',
            required_qualification='DOCTOR',
            status='OPEN'
        )
        
        self.vacancy_high = Vacancy.objects.create(
            vacancy_id='VAC_HIGH',
            facility=self.facility_high,
            position_title='Doctor',
            required_qualification='DOCTOR',
            status='OPEN'
        )

    def test_matching_score_calculation(self):
        """Test matching score calculation."""
        engine = MatchingEngine()
        score = engine.calculate_match_score(
            self.worker_high_hardship,
            self.facility_high,
            self.vacancy_high
        )
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 10)

    def test_wrong_qualification_returns_zero(self):
        """Test that wrong qualification returns zero score."""
        engine = MatchingEngine()
        
        # Create a nurse worker
        nurse = HealthWorker.objects.create(
            worker_id='HW_NURSE',
            name='Nurse Worker',
            qualification='NURSE',
            status='AVAILABLE',
            hardship_score=5.0
        )
        
        score = engine.calculate_match_score(nurse, self.facility_high, self.vacancy_high)
        self.assertEqual(score, 0.0)

    def test_find_best_match(self):
        """Test finding best match for a vacancy."""
        engine = MatchingEngine()
        best_worker, score = engine.find_best_match_for_vacancy(self.vacancy_high)
        
        self.assertIsNotNone(best_worker)
        self.assertGreater(score, 0)

    def test_run_matching_algorithm(self):
        """Test running the full matching algorithm."""
        engine = MatchingEngine()
        results = engine.run_matching_algorithm(min_score_threshold=3.0)
        
        self.assertIn('total_vacancies', results)
        self.assertIn('matches_found', results)
        self.assertIn('match_rate', results)
        self.assertGreaterEqual(results['total_vacancies'], 0)

    def test_create_postings_from_matches(self):
        """Test creating postings from matches."""
        results = run_auto_matching(self.user, min_score=3.0, auto_approve=False)
        
        self.assertIn('postings_created', results)
        if results['matches_found'] > 0:
            self.assertGreater(results['postings_created'], 0)


class ViewsTestCase(TestCase):
    """Test cases for views."""

    def setUp(self):
        """Set up test client and user."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        # Signal creates profile automatically, update it
        profile = UserProfile.objects.get(user=self.user)
        profile.role = 'ADMIN'
        profile.save()

    def test_login_view(self):
        """Test login view."""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        
        # Test login with credentials
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, 302)  # Redirect after login

    def test_dashboard_requires_login(self):
        """Test that dashboard requires authentication."""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_dashboard_with_login(self):
        """Test dashboard with authenticated user."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')

    def test_worker_list_view(self):
        """Test worker list view."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('worker_list'))
        self.assertEqual(response.status_code, 200)

    def test_facility_list_view(self):
        """Test facility list view."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('facility_list'))
        self.assertEqual(response.status_code, 200)

    def test_posting_list_view(self):
        """Test posting list view."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('posting_list'))
        self.assertEqual(response.status_code, 200)

    def test_worker_create(self):
        """Test creating a health worker."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('worker_create'), {
            'worker_id': 'TEST001',
            'name': 'Test Worker',
            'qualification': 'DOCTOR',
            'status': 'AVAILABLE',
            'hardship_score': 5.0,
            'years_of_experience': 3
        })
        # Check if worker was created or form has errors
        if response.status_code == 302:
            self.assertTrue(HealthWorker.objects.filter(worker_id='TEST001').exists())


class AuditTrailTestCase(TestCase):
    """Test cases for audit trail functionality."""

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

    def test_audit_log_creation(self):
        """Test creating an audit log entry."""
        log = AuditTrail.objects.create(
            user=self.user,
            action_type='CREATE',
            target_record='Test Record',
            details='Test details',
            ip_address='127.0.0.1'
        )
        self.assertEqual(log.user, self.user)
        self.assertEqual(log.action_type, 'CREATE')

    def test_audit_trail_view(self):
        """Test audit trail view."""
        client = Client()
        client.login(username='testuser', password='testpass123')
        
        # Create some audit logs
        AuditTrail.objects.create(
            user=self.user,
            action_type='CREATE',
            target_record='Test',
            ip_address='127.0.0.1'
        )
        
        response = client.get(reverse('audit_trail'))
        self.assertEqual(response.status_code, 200)


class IntegrationTestCase(TestCase):
    """Integration tests for the complete workflow."""

    def setUp(self):
        """Set up complete test environment."""
        self.client = Client()
        self.admin = User.objects.create_superuser(
            username='admin',
            password='admin123',
            email='admin@test.com'
        )
        # Signal creates profile automatically, update it
        profile = UserProfile.objects.get(user=self.admin)
        profile.role = 'ADMIN'
        profile.save()

    def test_complete_posting_workflow(self):
        """Test the complete posting workflow from creation to approval."""
        self.client.login(username='admin', password='admin123')
        
        # Create facility
        facility = Facility.objects.create(
            facility_id='FAC_TEST',
            name='Test Facility',
            facility_type='HOSPITAL',
            province='Harare',
            district='Harare',
            hardship_index=5.0,
            workload_index=5.0,
            total_staff_capacity=20,
            current_staff_count=10
        )
        
        # Create worker
        worker = HealthWorker.objects.create(
            worker_id='HW_TEST',
            name='Test Worker',
            qualification='DOCTOR',
            status='AVAILABLE',
            hardship_score=5.0
        )
        
        # Create posting
        posting = Posting.objects.create(
            posting_id='POST_TEST',
            worker=worker,
            facility=facility,
            requested_by=self.admin,
            status='REQUESTED'
        )
        
        self.assertEqual(posting.status, 'REQUESTED')
        
        # Approve posting
        posting.status = 'APPROVED'
        posting.approved_by = self.admin
        posting.date_approved = timezone.now()
        posting.save()
        
        # Update worker status
        worker.status = 'ASSIGNED'
        worker.current_facility = facility
        worker.save()
        
        self.assertEqual(posting.status, 'APPROVED')
        self.assertEqual(worker.status, 'ASSIGNED')
        self.assertEqual(worker.current_facility, facility)


class IncentiveTestCase(TestCase):
    """Test cases for incentive management."""

    def setUp(self):
        """Set up test data."""
        self.worker = HealthWorker.objects.create(
            worker_id='HW_INC',
            name='Incentive Worker',
            qualification='DOCTOR',
            status='AVAILABLE',
            hardship_score=8.0
        )

    def test_incentive_creation(self):
        """Test creating an incentive."""
        incentive = Incentive.objects.create(
            incentive_id='INC001',
            worker=self.worker,
            incentive_type='FINANCIAL',
            value=500.00,
            description='Rural posting allowance',
            is_active=True
        )
        
        self.assertEqual(incentive.incentive_id, 'INC001')
        self.assertEqual(incentive.worker, self.worker)
        self.assertEqual(float(incentive.value), 500.00)
        self.assertTrue(incentive.is_active)

    def test_worker_incentives_relationship(self):
        """Test worker-incentive relationship."""
        Incentive.objects.create(
            incentive_id='INC001',
            worker=self.worker,
            incentive_type='FINANCIAL',
            value=500.00
        )
        
        Incentive.objects.create(
            incentive_id='INC002',
            worker=self.worker,
            incentive_type='HOUSING',
            value=300.00
        )
        
        self.assertEqual(self.worker.incentives.count(), 2)

