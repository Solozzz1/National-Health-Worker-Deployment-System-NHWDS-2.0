"""
Rules-Based Matching Engine for Health Worker Deployment
Implements algorithm to match health workers to facility vacancies based on:
- Staffing norms
- Workload proxies
- Hardship indicators
"""

from django.db.models import Q
from ..models import HealthWorker, Facility, Vacancy, Posting
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class MatchingEngine:
    """
    Enhanced algorithm to automatically match available health workers to open vacancies.

    Scoring formula (updated):
    score = (0.40 * qualification_match) + (0.25 * experience_score) +
            (0.20 * hardship_preference) + (0.15 * equity_score) + bonuses

    Bonuses:
    - Preferred location match: +1.0
    - Specialization match: +0.5
    - Facility type preference: +0.5
    """

    # Weights for scoring algorithm (aligned with objectives)
    QUALIFICATION_WEIGHT = 0.40  # 40% - Qualification alignment
    EXPERIENCE_WEIGHT = 0.25      # 25% - Experience scoring
    HARDSHIP_WEIGHT = 0.20        # 20% - Hardship preference
    EQUITY_WEIGHT = 0.15          # 15% - Equity considerations
    
    def __init__(self):
        self.matches = []
        self.unmatched_vacancies = []
    
    def calculate_match_score_details(self, worker, facility, vacancy):
        """
        Calculate compatibility score between worker and facility using enhanced algorithm.

        Args:
            worker: HealthWorker instance
            facility: Facility instance
            vacancy: Vacancy instance

        Returns:
            dict: {
                'total_score': float (0-10),
                'components': {
                    'qualification': float,
                    'experience': float,
                    'hardship': float,
                    'equity': float,
                    'bonuses': dict
                }
            }
        """
        components = {
            'qualification': 0,
            'experience': 0,
            'hardship': 0,
            'equity': 0,
            'bonuses': {}
        }

        # 1. QUALIFICATION MATCH (40%) - Hard constraint + quality scoring
        if worker.qualification != vacancy.required_qualification:
            return {'total_score': 0.0, 'components': components, 'reason': 'Qualification mismatch'}

        # Perfect qualification match = 10 points * 40% = 4.0
        components['qualification'] = 10.0 * self.QUALIFICATION_WEIGHT

        # 2. EXPERIENCE SCORE (25%)
        # Scale: 0-2 years = 3/10, 3-5 years = 6/10, 6-10 years = 8/10, 10+ years = 10/10
        if worker.years_of_experience >= 10:
            exp_score = 10.0
        elif worker.years_of_experience >= 6:
            exp_score = 8.0
        elif worker.years_of_experience >= 3:
            exp_score = 6.0
        elif worker.years_of_experience >= 1:
            exp_score = 4.0
        else:
            exp_score = 2.0

        components['experience'] = exp_score * self.EXPERIENCE_WEIGHT

        # 3. HARDSHIP PREFERENCE (20%)
        # Higher worker hardship score + higher facility hardship = better match
        hardship_score = (worker.hardship_score + facility.hardship_index) / 2
        components['hardship'] = hardship_score * self.HARDSHIP_WEIGHT

        # 4. EQUITY SCORE (15%)
        # Prioritize hard-to-reach areas (high hardship facilities)
        # High hardship facilities get higher equity scores
        equity_score = facility.hardship_index
        components['equity'] = equity_score * self.EQUITY_WEIGHT

        # 5. BONUSES (up to +2.0 additional points)
        total_bonus = 0.0

        # Preferred location match (+1.0 points)
        if hasattr(worker, 'preferred_province') and worker.preferred_province:
            if worker.preferred_province == facility.province:
                components['bonuses']['location_match'] = 1.0
                total_bonus += 1.0
        elif worker.province and worker.province == facility.province:
            # Fallback to current province if preferred not set
            components['bonuses']['current_location_match'] = 0.5
            total_bonus += 0.5

        # Specialization match (+0.5 points)
        if worker.specialization and vacancy.required_specialization:
            if worker.specialization.lower() == vacancy.required_specialization.lower():
                components['bonuses']['specialization_match'] = 0.5
                total_bonus += 0.5

        # Facility type preference match (+0.5 points)
        if hasattr(worker, 'preferred_facility_type') and worker.preferred_facility_type:
            if worker.preferred_facility_type == facility.facility_type:
                components['bonuses']['facility_type_match'] = 0.5
                total_bonus += 0.5

        # Relocation willingness bonus (for distant assignments)
        if hasattr(worker, 'willing_to_relocate'):
            if worker.willing_to_relocate and facility.province != worker.province:
                components['bonuses']['relocation_willingness'] = 0.2
                total_bonus += 0.2

        # Calculate total score
        total_score = (
            components['qualification'] +
            components['experience'] +
            components['hardship'] +
            components['equity'] +
            total_bonus
        )

        return {
            'total_score': round(total_score, 2),
            'components': components,
            'reason': 'Valid match'
        }

    def calculate_match_score(self, worker, facility, vacancy):
        """
        Backward-compatible API returning just the float score.
        Tests expect a numeric score, while internal engine uses detailed dicts.
        """
        details = self.calculate_match_score_details(worker, facility, vacancy)
        return details['total_score']
    
    def find_best_match_details_for_vacancy(self, vacancy):
        """
        Find the best available worker for a given vacancy, returning detailed score data.

        Args:
            vacancy: Vacancy instance

        Returns:
            tuple: (best_worker, score_data) or (None, None) if no match found
            score_data format: {'total_score': float, 'components': dict, 'reason': str}
        """
        # Get all available workers with matching qualification
        available_workers = HealthWorker.objects.filter(
            status='AVAILABLE',
            qualification=vacancy.required_qualification
        )

        if not available_workers.exists():
            return None, None

        best_worker = None
        best_score_data = None
        best_total_score = 0

        for worker in available_workers:
            score_data = self.calculate_match_score_details(worker, vacancy.facility, vacancy)

            if score_data['total_score'] > best_total_score:
                best_total_score = score_data['total_score']
                best_worker = worker
                best_score_data = score_data

        return best_worker, best_score_data

    def find_best_match_for_vacancy(self, vacancy):
        """
        Backward-compatible version returning (best_worker, best_score_float).
        Tests expect a numeric score.
        """
        best_worker, score_data = self.find_best_match_details_for_vacancy(vacancy)
        if score_data is None:
            return best_worker, None
        return best_worker, score_data['total_score']
    
    def generate_posting_id(self):
        """Generate unique posting ID."""
        timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
        count = Posting.objects.count() + 1
        return f"POST{timestamp}{count:04d}"
    
    def run_matching_algorithm(self, min_score_threshold=3.0):
        """
        Run the matching algorithm for all open vacancies.

        Args:
            min_score_threshold: Minimum score required for a match (default: 3.0)

        Returns:
            dict: Results containing matches with detailed scoring and statistics
        """
        self.matches = []
        self.unmatched_vacancies = []

        # Get all open vacancies
        open_vacancies = Vacancy.objects.filter(status='OPEN').select_related('facility')

        logger.info(f"Starting matching algorithm for {open_vacancies.count()} open vacancies")

        for vacancy in open_vacancies:
            worker, score_data = self.find_best_match_details_for_vacancy(vacancy)

            if worker and score_data and score_data['total_score'] >= min_score_threshold:
                self.matches.append({
                    'vacancy': vacancy,
                    'worker': worker,
                    'facility': vacancy.facility,
                    'score': score_data['total_score'],
                    'score_components': score_data['components']  # Store detailed breakdown
                })
                logger.info(f"Match found: {worker.name} -> {vacancy.facility.name} (Score: {score_data['total_score']})")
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
                posting.date_approved = timezone.now()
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

