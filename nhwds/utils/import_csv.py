"""
CSV/Excel import utilities for bulk data loading.
Supports importing workers, facilities, and vacancies.
"""

import csv
import io
from django.db import transaction
from ..models import HealthWorker, Facility, Vacancy
from .constants import PROVINCES


class CSVImportService:
    """
    Handle bulk import of data from CSV files.
    """
    
    def __init__(self):
        self.errors = []
        self.success_count = 0
        self.skip_count = 0
    
    def import_workers_from_csv(self, csv_file):
        """
        Import health workers from CSV file.
        
        Expected CSV columns:
        worker_id, name, qualification, specialization, status, province,
        district, hardship_score, years_of_experience, email, phone_number
        
        Args:
            csv_file: Uploaded CSV file
        
        Returns:
            dict: Import results
        """
        self.errors = []
        self.success_count = 0
        self.skip_count = 0
        
        try:
            # Read CSV file
            decoded_file = csv_file.read().decode('utf-8')
            io_string = io.StringIO(decoded_file)
            reader = csv.DictReader(io_string)
            
            with transaction.atomic():
                for row_num, row in enumerate(reader, start=2):  # Start at 2 (header is row 1)
                    try:
                        self._process_worker_row(row, row_num)
                    except Exception as e:
                        self.errors.append(f"Row {row_num}: {str(e)}")
                        self.skip_count += 1
        
        except Exception as e:
            self.errors.append(f"File processing error: {str(e)}")
        
        return {
            'success_count': self.success_count,
            'skip_count': self.skip_count,
            'errors': self.errors
        }
    
    def _process_worker_row(self, row, row_num):
        """Process a single worker row."""
        worker_id = row.get('worker_id', '').strip()
        
        if not worker_id:
            raise ValueError("worker_id is required")
        
        # Check if worker already exists
        if HealthWorker.objects.filter(worker_id=worker_id).exists():
            raise ValueError(f"Worker {worker_id} already exists")
        
        # Validate qualification
        qualification = row.get('qualification', '').strip().upper()
        valid_quals = [q[0] for q in HealthWorker.QUALIFICATION_CHOICES]
        if qualification not in valid_quals:
            raise ValueError(f"Invalid qualification: {qualification}")
        
        # Validate status
        status = row.get('status', 'AVAILABLE').strip().upper()
        valid_statuses = [s[0] for s in HealthWorker.STATUS_CHOICES]
        if status not in valid_statuses:
            status = 'AVAILABLE'
        
        # Normalize and validate province
        raw_province = (row.get('province', '') or '').strip()
        province = raw_province if not raw_province else self._normalize_province(raw_province)
        if province and province not in PROVINCES:
            raise ValueError(f"Invalid province: {raw_province}")

        # Create worker
        worker = HealthWorker.objects.create(
            worker_id=worker_id,
            name=row.get('name', '').strip(),
            qualification=qualification,
            specialization=row.get('specialization', '').strip() or None,
            status=status,
            province=province or None,
            district=row.get('district', '').strip() or None,
            hardship_score=float(row.get('hardship_score', 5.0)),
            years_of_experience=int(row.get('years_of_experience', 0)),
            email=row.get('email', '').strip() or None,
            phone_number=row.get('phone_number', '').strip() or None
        )
        
        self.success_count += 1
    
    def import_facilities_from_csv(self, csv_file):
        """
        Import facilities from CSV file.
        
        Expected CSV columns:
        facility_id, name, facility_type, province, district, address,
        hardship_index, workload_index, total_staff_capacity, current_staff_count
        
        Args:
            csv_file: Uploaded CSV file
        
        Returns:
            dict: Import results
        """
        self.errors = []
        self.success_count = 0
        self.skip_count = 0
        
        try:
            decoded_file = csv_file.read().decode('utf-8')
            io_string = io.StringIO(decoded_file)
            reader = csv.DictReader(io_string)
            
            with transaction.atomic():
                for row_num, row in enumerate(reader, start=2):
                    try:
                        self._process_facility_row(row, row_num)
                    except Exception as e:
                        self.errors.append(f"Row {row_num}: {str(e)}")
                        self.skip_count += 1
        
        except Exception as e:
            self.errors.append(f"File processing error: {str(e)}")
        
        return {
            'success_count': self.success_count,
            'skip_count': self.skip_count,
            'errors': self.errors
        }
    
    def _process_facility_row(self, row, row_num):
        """Process a single facility row."""
        facility_id = row.get('facility_id', '').strip()
        
        if not facility_id:
            raise ValueError("facility_id is required")
        
        if Facility.objects.filter(facility_id=facility_id).exists():
            raise ValueError(f"Facility {facility_id} already exists")
        
        # Validate facility type
        facility_type = row.get('facility_type', '').strip().upper()
        valid_types = [t[0] for t in Facility.FACILITY_TYPES]
        if facility_type not in valid_types:
            raise ValueError(f"Invalid facility_type: {facility_type}")
        
        # Normalize and validate province
        raw_province = (row.get('province', '') or '').strip()
        province = self._normalize_province(raw_province)
        if province not in PROVINCES:
            raise ValueError(f"Invalid province: {raw_province}")

        facility = Facility.objects.create(
            facility_id=facility_id,
            name=row.get('name', '').strip(),
            facility_type=facility_type,
            province=province,
            district=row.get('district', '').strip(),
            address=row.get('address', '').strip() or None,
            hardship_index=float(row.get('hardship_index', 5.0)),
            workload_index=float(row.get('workload_index', 5.0)),
            total_staff_capacity=int(row.get('total_staff_capacity', 0)),
            current_staff_count=int(row.get('current_staff_count', 0))
        )
        
        self.success_count += 1

    def _normalize_province(self, value: str) -> str:
        """Normalize user-provided province strings to canonical names when possible."""
        v = value.strip()
        # Simple normalization: title case and collapse spaces
        v = ' '.join(v.split())
        # Handle common case variations
        # Already canonical list is title-cased; try direct match first
        if v in PROVINCES:
            return v
        # Try case-insensitive exact match
        for p in PROVINCES:
            if p.lower() == v.lower():
                return p
        return v
    
    def import_vacancies_from_csv(self, csv_file):
        """
        Import vacancies from CSV file.
        
        Expected CSV columns:
        vacancy_id, facility_id, position_title, required_qualification,
        required_specialization, status, description
        
        Args:
            csv_file: Uploaded CSV file
        
        Returns:
            dict: Import results
        """
        self.errors = []
        self.success_count = 0
        self.skip_count = 0
        
        try:
            decoded_file = csv_file.read().decode('utf-8')
            io_string = io.StringIO(decoded_file)
            reader = csv.DictReader(io_string)
            
            with transaction.atomic():
                for row_num, row in enumerate(reader, start=2):
                    try:
                        self._process_vacancy_row(row, row_num)
                    except Exception as e:
                        self.errors.append(f"Row {row_num}: {str(e)}")
                        self.skip_count += 1
        
        except Exception as e:
            self.errors.append(f"File processing error: {str(e)}")
        
        return {
            'success_count': self.success_count,
            'skip_count': self.skip_count,
            'errors': self.errors
        }
    
    def _process_vacancy_row(self, row, row_num):
        """Process a single vacancy row."""
        vacancy_id = row.get('vacancy_id', '').strip()
        facility_id = row.get('facility_id', '').strip()
        
        if not vacancy_id:
            raise ValueError("vacancy_id is required")
        if not facility_id:
            raise ValueError("facility_id is required")
        
        if Vacancy.objects.filter(vacancy_id=vacancy_id).exists():
            raise ValueError(f"Vacancy {vacancy_id} already exists")
        
        # Get facility
        try:
            facility = Facility.objects.get(facility_id=facility_id)
        except Facility.DoesNotExist:
            raise ValueError(f"Facility {facility_id} not found")
        
        # Validate qualification
        qualification = row.get('required_qualification', '').strip().upper()
        valid_quals = [q[0] for q in HealthWorker.QUALIFICATION_CHOICES]
        if qualification not in valid_quals:
            raise ValueError(f"Invalid qualification: {qualification}")
        
        # Validate status
        status = row.get('status', 'OPEN').strip().upper()
        valid_statuses = [s[0] for s in Vacancy.STATUS_CHOICES]
        if status not in valid_statuses:
            status = 'OPEN'
        
        vacancy = Vacancy.objects.create(
            vacancy_id=vacancy_id,
            facility=facility,
            position_title=row.get('position_title', '').strip(),
            required_qualification=qualification,
            required_specialization=row.get('required_specialization', '').strip() or None,
            status=status,
            description=row.get('description', '').strip() or None
        )
        
        self.success_count += 1
    
    def generate_sample_csv_workers(self):
        """Generate a sample CSV template for workers."""
        headers = [
            'worker_id', 'name', 'qualification', 'specialization', 'status',
            'province', 'district', 'hardship_score', 'years_of_experience',
            'email', 'phone_number'
        ]
        
        sample_data = [
            {
                'worker_id': 'HW0001',
                'name': 'John Doe',
                'qualification': 'DOCTOR',
                'specialization': 'General Practice',
                'status': 'AVAILABLE',
                'province': 'Harare',
                'district': 'Harare Central',
                'hardship_score': '7.0',
                'years_of_experience': '5',
                'email': 'john.doe@example.com',
                'phone_number': '+263771234567'
            }
        ]
        
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=headers)
        writer.writeheader()
        for row in sample_data:
            writer.writerow(row)
        
        return output.getvalue()
    
    def generate_sample_csv_facilities(self):
        """Generate a sample CSV template for facilities."""
        headers = [
            'facility_id', 'name', 'facility_type', 'province', 'district',
            'address', 'hardship_index', 'workload_index',
            'total_staff_capacity', 'current_staff_count'
        ]
        
        sample_data = [
            {
                'facility_id': 'FAC0001',
                'name': 'Central Hospital',
                'facility_type': 'HOSPITAL',
                'province': 'Harare',
                'district': 'Harare Central',
                'address': '123 Main Street',
                'hardship_index': '3.5',
                'workload_index': '6.0',
                'total_staff_capacity': '50',
                'current_staff_count': '35'
            }
        ]
        
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=headers)
        writer.writeheader()
        for row in sample_data:
            writer.writerow(row)
        
        return output.getvalue()

