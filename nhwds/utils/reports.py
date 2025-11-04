"""
Advanced reporting utilities for NHWDS.
Generates comprehensive reports for various stakeholders.
"""

from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
import csv
from io import StringIO, BytesIO
from ..models import HealthWorker, Facility, Posting, Vacancy, Incentive


class ReportGenerator:
    """Generate various reports for the system."""
    
    def __init__(self):
        self.report_date = timezone.now()
    
    def generate_quarterly_posting_report(self, quarter_start, quarter_end):
        """
        Generate quarterly posting report as required by MOHCC.
        
        Args:
            quarter_start: Start date of quarter
            quarter_end: End date of quarter
        
        Returns:
            dict: Report data
        """
        postings = Posting.objects.filter(
            date_posted__gte=quarter_start,
            date_posted__lte=quarter_end
        ).select_related('worker', 'facility', 'approved_by')
        
        report_data = {
            'period': f"{quarter_start.strftime('%Y-%m-%d')} to {quarter_end.strftime('%Y-%m-%d')}",
            'total_postings': postings.count(),
            'approved_postings': postings.filter(status='APPROVED').count(),
            'rejected_postings': postings.filter(status='REJECTED').count(),
            'pending_postings': postings.filter(status='REQUESTED').count(),
            'by_province': {},
            'by_qualification': {},
            'average_time_to_approval': 0,
            'postings': []
        }
        
        # By province
        for posting in postings:
            province = posting.facility.province
            if province not in report_data['by_province']:
                report_data['by_province'][province] = 0
            report_data['by_province'][province] += 1
        
        # By qualification
        for posting in postings:
            qual = posting.worker.get_qualification_display()
            if qual not in report_data['by_qualification']:
                report_data['by_qualification'][qual] = 0
            report_data['by_qualification'][qual] += 1
        
        # Calculate average time to approval
        approved = postings.filter(status='APPROVED', date_approved__isnull=False)
        total_days = 0
        count = 0
        for posting in approved:
            days = (posting.date_approved - posting.date_posted).days
            total_days += days
            count += 1
        
        if count > 0:
            report_data['average_time_to_approval'] = round(total_days / count, 2)
        
        # Add posting details
        for posting in postings:
            report_data['postings'].append({
                'posting_id': posting.posting_id,
                'worker_name': posting.worker.name,
                'worker_qualification': posting.worker.get_qualification_display(),
                'facility_name': posting.facility.name,
                'province': posting.facility.province,
                'status': posting.get_status_display(),
                'date_posted': posting.date_posted.strftime('%Y-%m-%d'),
                'matching_score': posting.matching_score or 'N/A'
            })
        
        return report_data
    
    def generate_vacancy_analysis_report(self):
        """Generate comprehensive vacancy analysis."""
        vacancies = Vacancy.objects.all().select_related('facility')
        
        report = {
            'total_vacancies': vacancies.count(),
            'open_vacancies': vacancies.filter(status='OPEN').count(),
            'filled_vacancies': vacancies.filter(status='FILLED').count(),
            'by_province': {},
            'by_qualification': {},
            'by_facility_type': {},
            'high_hardship_vacancies': 0,
            'rural_vacancies': 0
        }
        
        for vacancy in vacancies:
            # By province
            province = vacancy.facility.province
            if province not in report['by_province']:
                report['by_province'][province] = {'open': 0, 'filled': 0}
            if vacancy.status == 'OPEN':
                report['by_province'][province]['open'] += 1
            else:
                report['by_province'][province]['filled'] += 1
            
            # By qualification
            qual = vacancy.get_required_qualification_display()
            if qual not in report['by_qualification']:
                report['by_qualification'][qual] = 0
            if vacancy.status == 'OPEN':
                report['by_qualification'][qual] += 1
            
            # By facility type
            ftype = vacancy.facility.get_facility_type_display()
            if ftype not in report['by_facility_type']:
                report['by_facility_type'][ftype] = 0
            if vacancy.status == 'OPEN':
                report['by_facility_type'][ftype] += 1
            
            # High hardship
            if vacancy.facility.hardship_index >= 7.0 and vacancy.status == 'OPEN':
                report['high_hardship_vacancies'] += 1
            
            # Rural facilities
            if vacancy.facility.facility_type in ['RURAL_HEALTH_CENTER', 'CLINIC'] and vacancy.status == 'OPEN':
                report['rural_vacancies'] += 1
        
        return report
    
    def generate_workforce_distribution_report(self):
        """Generate workforce distribution analysis."""
        workers = HealthWorker.objects.all().select_related('current_facility')
        facilities = Facility.objects.all()
        
        report = {
            'total_workers': workers.count(),
            'available_workers': workers.filter(status='AVAILABLE').count(),
            'assigned_workers': workers.filter(status='ASSIGNED').count(),
            'workers_by_province': {},
            'workers_by_qualification': {},
            'facility_fill_rates': [],
            'average_experience': 0,
            'high_hardship_assignments': 0
        }
        
        # By province
        provinces = workers.values('province').distinct()
        for p in provinces:
            province = p['province']
            if province:
                count = workers.filter(province=province).count()
                report['workers_by_province'][province] = count
        
        # By qualification
        qualifications = workers.values('qualification').annotate(count=Count('qualification'))
        for q in qualifications:
            qual_display = dict(HealthWorker.QUALIFICATION_CHOICES).get(q['qualification'], q['qualification'])
            report['workers_by_qualification'][qual_display] = q['count']
        
        # Average experience
        avg_exp = workers.aggregate(Avg('years_of_experience'))
        report['average_experience'] = round(avg_exp['years_of_experience__avg'] or 0, 2)
        
        # High hardship assignments
        report['high_hardship_assignments'] = workers.filter(
            current_facility__hardship_index__gte=7.0,
            status='ASSIGNED'
        ).count()
        
        # Facility fill rates
        for facility in facilities:
            if facility.total_staff_capacity > 0:
                report['facility_fill_rates'].append({
                    'facility_name': facility.name,
                    'province': facility.province,
                    'fill_rate': round(facility.fill_rate, 2),
                    'capacity': facility.total_staff_capacity,
                    'current_staff': facility.current_staff_count,
                    'hardship_index': facility.hardship_index
                })
        
        return report
    
    def generate_incentive_utilization_report(self):
        """Generate incentive utilization report."""
        incentives = Incentive.objects.all().select_related('worker', 'posting')
        
        report = {
            'total_incentives': incentives.count(),
            'active_incentives': incentives.filter(is_active=True).count(),
            'total_value': 0,
            'by_type': {},
            'by_province': {},
            'average_incentive_value': 0,
            'workers_with_incentives': 0
        }
        
        # Calculate totals
        total_value = sum(float(i.value) for i in incentives)
        report['total_value'] = round(total_value, 2)
        
        if incentives.count() > 0:
            report['average_incentive_value'] = round(total_value / incentives.count(), 2)
        
        # By type
        for incentive in incentives:
            itype = incentive.get_incentive_type_display()
            if itype not in report['by_type']:
                report['by_type'][itype] = {'count': 0, 'value': 0}
            report['by_type'][itype]['count'] += 1
            report['by_type'][itype]['value'] += float(incentive.value)
        
        # Workers with incentives
        report['workers_with_incentives'] = incentives.values('worker').distinct().count()
        
        return report
    
    def export_to_csv(self, data, filename, headers):
        """
        Export data to CSV format.
        
        Args:
            data: List of dictionaries
            filename: Name for the CSV file
            headers: List of column headers
        
        Returns:
            StringIO: CSV content
        """
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=headers)
        writer.writeheader()
        for row in data:
            writer.writerow(row)
        
        return output.getvalue()
    
    def generate_nhwa_indicators_report(self):
        """
        Generate NHWA (National Health Workforce Accounts) indicators.
        Aligns with global NHWA standards.
        """
        workers = HealthWorker.objects.all()
        facilities = Facility.objects.all()
        postings = Posting.objects.filter(
            date_posted__gte=timezone.now() - timedelta(days=365)
        )
        
        report = {
            'stock_indicators': {
                'total_health_workers': workers.count(),
                'doctors': workers.filter(qualification='DOCTOR').count(),
                'nurses': workers.filter(qualification='NURSE').count(),
                'midwives': workers.filter(qualification='MIDWIFE').count(),
                'pharmacists': workers.filter(qualification='PHARMACIST').count(),
                'lab_technicians': workers.filter(qualification='LAB_TECHNICIAN').count(),
                'density_per_10000': 0  # Would need population data
            },
            'distribution_indicators': {
                'urban_workers': 0,
                'rural_workers': 0,
                'high_hardship_posts': workers.filter(
                    current_facility__hardship_index__gte=7.0
                ).count(),
                'facility_types': {}
            },
            'flow_indicators': {
                'new_postings_last_year': postings.count(),
                'approved_postings': postings.filter(status='APPROVED').count(),
                'transfers': 0,  # Count workers with multiple postings
                'attrition_rate': 0  # Would need exit data
            },
            'performance_indicators': {
                'average_fill_rate': 0,
                'vacancy_rate': 0,
                'time_to_fill': 0
            }
        }
        
        # Calculate urban vs rural
        for worker in workers.filter(status='ASSIGNED'):
            if worker.current_facility:
                if worker.current_facility.facility_type in ['RURAL_HEALTH_CENTER', 'CLINIC']:
                    report['distribution_indicators']['rural_workers'] += 1
                else:
                    report['distribution_indicators']['urban_workers'] += 1
        
        # Facility types distribution
        facility_types = workers.filter(status='ASSIGNED').values(
            'current_facility__facility_type'
        ).annotate(count=Count('worker_id'))
        
        for ft in facility_types:
            if ft['current_facility__facility_type']:
                ftype = dict(Facility.FACILITY_TYPES).get(
                    ft['current_facility__facility_type'], 
                    ft['current_facility__facility_type']
                )
                report['distribution_indicators']['facility_types'][ftype] = ft['count']
        
        # Calculate average fill rate
        total_capacity = sum(f.total_staff_capacity for f in facilities if f.total_staff_capacity > 0)
        total_current = sum(f.current_staff_count for f in facilities if f.total_staff_capacity > 0)
        if total_capacity > 0:
            report['performance_indicators']['average_fill_rate'] = round(
                (total_current / total_capacity) * 100, 2
            )
            report['performance_indicators']['vacancy_rate'] = round(
                ((total_capacity - total_current) / total_capacity) * 100, 2
            )
        
        # Average time to fill
        approved = postings.filter(status='APPROVED', date_approved__isnull=False)
        if approved.exists():
            total_days = sum(
                (p.date_approved - p.date_posted).days for p in approved
            )
            report['performance_indicators']['time_to_fill'] = round(
                total_days / approved.count(), 2
            )
        
        return report

