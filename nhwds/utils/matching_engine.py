"""
Rules-Based Matching Engine for Health Worker Deployment
Implements algorithm to match health workers to facility vacancies based on:
- Staffing norms
- Workload proxies
- Hardship indicators
"""

from django.db.models import Q
from ..models import HealthWorker, Facility, Vacancy, Posting
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MatchingEngine:
    """
    Algorithm to automatically match available health workers to open vacancies.
    Scoring formula: score = (0.5 * hardship_compatibility) + (0.3 * facility_hardship) + (0.2 * workload)
    """
    
    # Weights for scoring algorithm
    HARDSHIP_WEIGHT = 0.5
    FACILITY_HARDSHIP_WEIGHT = 0.3
    WORKLOAD_WEIGHT = 0.2
    
    def __init__(self):
        self.matches = []
        self.unmatched_vacancies = []
    
    def calculate_match_score(self, worker, facility, vacancy):
        """
        Calculate compatibility score between worker and facility.
        
        Args:
            worker: HealthWorker instance
            facility: Facility instance
            vacancy: Vacancy instance
        
        Returns:
            float: Matching score (0-10, higher is better match)
        """
        # Check qualification match
        if worker.qualification != vacancy.required_qualification:
            return 0.0  # No match if qualifications don't align
        
        # Calculate hardship compatibility (higher worker score + higher facility hardship = better)
        hardship_compatibility = (worker.hardship_score + facility.hardship_index) / 2
        
        # Facility hardship component
        facility_hardship_component = facility.hardship_index
        
        # Workload component
        workload_component = facility.workload_index
        
        # Calculate weighted score
        score = (
            self.HARDSHIP_WEIGHT * hardship_compatibility +
            self.FACILITY_HARDSHIP_WEIGHT * facility_hardship_component +
            self.WORKLOAD_WEIGHT * workload_component
        )
        
        # Bonus for experience
        if worker.years_of_experience > 5:
            score += 0.5
        
        # Bonus for location preference match
        if worker.province and worker.province == facility.province:
            score += 0.3
        
        return round(score, 2)
    
    def find_best_match_for_vacancy(self, vacancy):
        """
        Find the best available worker for a given vacancy.
        
        Args:
            vacancy: Vacancy instance
        
        Returns:
            tuple: (best_worker, score) or (None, 0) if no match found
        """
        # Get all available workers with matching qualification
        available_workers = HealthWorker.objects.filter(
            status='AVAILABLE',
            qualification=vacancy.required_qualification
        )
        
        if not available_workers.exists():
            return None, 0
        
        best_worker = None
        best_score = 0
        
        for worker in available_workers:
            score = self.calculate_match_score(worker, vacancy.facility, vacancy)
            
            if score > best_score:
                best_score = score
                best_worker = worker
        
        return best_worker, best_score
    
    def generate_posting_id(self):
        """Generate unique posting ID."""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        count = Posting.objects.count() + 1
        return f"POST{timestamp}{count:04d}"
    
    def run_matching_algorithm(self, min_score_threshold=3.0):
        """
        Run the matching algorithm for all open vacancies.
        
        Args:
            min_score_threshold: Minimum score required for a match (default: 3.0)
        
        Returns:
            dict: Results containing matches and statistics
        """
        self.matches = []
        self.unmatched_vacancies = []
        
        # Get all open vacancies
        open_vacancies = Vacancy.objects.filter(status='OPEN').select_related('facility')
        
        logger.info(f"Starting matching algorithm for {open_vacancies.count()} open vacancies")
        
        for vacancy in open_vacancies:
            worker, score = self.find_best_match_for_vacancy(vacancy)
            
            if worker and score >= min_score_threshold:
                self.matches.append({
                    'vacancy': vacancy,
                    'worker': worker,
                    'facility': vacancy.facility,
                    'score': score
                })
                logger.info(f"Match found: {worker.name} -> {vacancy.facility.name} (Score: {score})")
            else:
                self.unmatched_vacancies.append(vacancy)
                logger.warning(f"No suitable match found for vacancy: {vacancy.vacancy_id}")
        
        results = {
            'total_vacancies': open_vacancies.count(),
            'matches_found': len(self.matches),
            'unmatched_vacancies': len(self.unmatched_vacancies),
            'match_rate': (len(self.matches) / open_vacancies.count() * 100) if open_vacancies.count() > 0 else 0,
            'matches': self.matches,
            'unmatched': self.unmatched_vacancies
        }
        
        return results
    
    def create_postings_from_matches(self, user, auto_approve=False):
        """
        Create posting records from matched workers and vacancies.
        
        Args:
            user: User creating the postings
            auto_approve: Whether to auto-approve postings (default: False)
        
        Returns:
            list: Created Posting instances
        """
        created_postings = []
        
        for match in self.matches:
            posting_id = self.generate_posting_id()
            
            status = 'APPROVED' if auto_approve else 'REQUESTED'
            
            posting = Posting.objects.create(
                posting_id=posting_id,
                worker=match['worker'],
                facility=match['facility'],
                vacancy=match['vacancy'],
                status=status,
                requested_by=user,
                matching_score=match['score'],
                notes=f"Auto-generated by matching algorithm. Score: {match['score']}"
            )
            
            if auto_approve:
                posting.approved_by = user
                posting.date_approved = datetime.now()
                posting.save()
            
            created_postings.append(posting)
            logger.info(f"Created posting: {posting.posting_id}")
        
        return created_postings
    
    def get_matching_statistics(self):
        """
        Get statistics about the matching process.
        
        Returns:
            dict: Statistics dictionary
        """
        if not self.matches:
            return {'message': 'No matches have been generated yet'}
        
        scores = [match['score'] for match in self.matches]
        
        stats = {
            'total_matches': len(self.matches),
            'average_score': sum(scores) / len(scores) if scores else 0,
            'highest_score': max(scores) if scores else 0,
            'lowest_score': min(scores) if scores else 0,
            'unmatched_count': len(self.unmatched_vacancies)
        }
        
        return stats


def run_auto_matching(user, min_score=3.0, auto_approve=False):
    """
    Convenience function to run the entire matching process.
    
    Args:
        user: User running the matching
        min_score: Minimum matching score threshold
        auto_approve: Whether to auto-approve generated postings
    
    Returns:
        dict: Complete results including postings and statistics
    """
    engine = MatchingEngine()
    results = engine.run_matching_algorithm(min_score_threshold=min_score)
    
    if results['matches_found'] > 0:
        postings = engine.create_postings_from_matches(user, auto_approve)
        results['postings_created'] = len(postings)
        results['postings'] = postings
    else:
        results['postings_created'] = 0
        results['postings'] = []
    
    results['statistics'] = engine.get_matching_statistics()
    
    return results

