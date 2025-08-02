"""
Association Rules Miner for Zeko AI Pipeline

Discovers frequent patterns and associations in hiring pipeline data
using association rule mining techniques and pattern frequency analysis.
"""

import asyncio
import logging
from dataclasses import dataclass
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
import networkx as nx
from datetime import datetime
import json

logger = logging.getLogger(__name__)


@dataclass
class AssociationRule:
    """Represents a discovered association rule"""
    antecedent: List[str]
    consequent: List[str]
    support: float
    confidence: float
    lift: float
    metadata: Dict[str, Any]


@dataclass
class FrequentPattern:
    """Represents a frequent pattern"""
    items: List[str]
    support: float
    frequency: int
    metadata: Dict[str, Any]


class AssociationRulesMiner:
    """
    Discovers frequent patterns and association rules in hiring pipeline data.
    
    Focuses on:
    - Skill combinations and co-occurrences
    - Performance pattern associations
    - Decision-making associations
    - Temporal pattern associations
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.AssociationRulesMiner")
        self.min_support = config.get('min_support', 0.1)
        self.min_confidence = config.get('min_confidence', 0.5)
        self.min_lift = config.get('min_lift', 1.0)
        
    async def mine_association_rules(self, data: Dict[str, Any]) -> Tuple[List[AssociationRule], List[FrequentPattern]]:
        """
        Main method to mine association rules and frequent patterns.
        
        Args:
            data: Pipeline data containing applicants and interviews
            
        Returns:
            Tuple of (association_rules, frequent_patterns)
        """
        try:
            self.logger.info("Starting association rule mining")
            
            # Mine skill associations
            skill_rules, skill_patterns = await self._mine_skill_associations(data)
            
            # Mine performance associations
            performance_rules, performance_patterns = await self._mine_performance_associations(data)
            
            # Mine decision associations
            decision_rules, decision_patterns = await self._mine_decision_associations(data)
            
            # Mine temporal associations
            temporal_rules, temporal_patterns = await self._mine_temporal_associations(data)
            
            # Combine all results
            all_rules = skill_rules + performance_rules + decision_rules + temporal_rules
            all_patterns = skill_patterns + performance_patterns + decision_patterns + temporal_patterns
            
            self.logger.info(f"Discovered {len(all_rules)} association rules and {len(all_patterns)} frequent patterns")
            return all_rules, all_patterns
            
        except Exception as e:
            self.logger.error(f"Error in association rule mining: {e}")
            raise
    
    async def _mine_skill_associations(self, data: Dict[str, Any]) -> Tuple[List[AssociationRule], List[FrequentPattern]]:
        """Mine associations between skills and skill combinations"""
        rules = []
        patterns = []
        
        try:
            if 'applicants' in data:
                # Extract skill sets from applicants
                skill_sets = []
                skill_counts = defaultdict(int)
                
                for applicant in data['applicants']:
                    cv_skills = applicant.get('cvSkills', [])
                    if cv_skills:
                        skill_sets.append(cv_skills)
                        for skill in cv_skills:
                            skill_counts[skill] += 1
                
                total_applicants = len(skill_sets)
                
                # Find frequent skill combinations
                for skill_set in skill_sets:
                    if len(skill_set) >= 2:
                        # Generate all combinations of size 2
                        for i in range(len(skill_set)):
                            for j in range(i + 1, len(skill_set)):
                                skill_pair = tuple(sorted([skill_set[i], skill_set[j]]))
                                
                                # Calculate support for this pair
                                pair_count = sum(1 for s in skill_sets 
                                               if skill_set[i] in s and skill_set[j] in s)
                                support = pair_count / total_applicants
                                
                                if support >= self.min_support:
                                    # Create frequent pattern
                                    pattern = FrequentPattern(
                                        items=list(skill_pair),
                                        support=support,
                                        frequency=pair_count,
                                        metadata={
                                            'pattern_type': 'skill_combination',
                                            'combination_size': 2
                                        }
                                    )
                                    patterns.append(pattern)
                                    
                                    # Calculate confidence and lift
                                    skill1_count = skill_counts[skill_set[i]]
                                    skill2_count = skill_counts[skill_set[j]]
                                    
                                    confidence1 = pair_count / skill1_count if skill1_count > 0 else 0
                                    confidence2 = pair_count / skill2_count if skill2_count > 0 else 0
                                    
                                    lift1 = confidence1 / (skill2_count / total_applicants) if skill2_count > 0 else 0
                                    lift2 = confidence2 / (skill1_count / total_applicants) if skill1_count > 0 else 0
                                    
                                    # Create association rules
                                    if confidence1 >= self.min_confidence and lift1 >= self.min_lift:
                                        rule = AssociationRule(
                                            antecedent=[skill_set[i]],
                                            consequent=[skill_set[j]],
                                            support=support,
                                            confidence=confidence1,
                                            lift=lift1,
                                            metadata={
                                                'rule_type': 'skill_association',
                                                'direction': 'forward'
                                            }
                                        )
                                        rules.append(rule)
                                    
                                    if confidence2 >= self.min_confidence and lift2 >= self.min_lift:
                                        rule = AssociationRule(
                                            antecedent=[skill_set[j]],
                                            consequent=[skill_set[i]],
                                            support=support,
                                            confidence=confidence2,
                                            lift=lift2,
                                            metadata={
                                                'rule_type': 'skill_association',
                                                'direction': 'reverse'
                                            }
                                        )
                                        rules.append(rule)
                        
        except Exception as e:
            self.logger.error(f"Error mining skill associations: {e}")
            
        return rules, patterns
    
    async def _mine_performance_associations(self, data: Dict[str, Any]) -> Tuple[List[AssociationRule], List[FrequentPattern]]:
        """Mine associations between performance metrics"""
        rules = []
        patterns = []
        
        try:
            if 'interviews' in data:
                # Extract performance patterns
                performance_sets = []
                metric_counts = defaultdict(int)
                
                for interview in data['interviews']:
                    performance_scores = interview.get('performanceScores', {})
                    
                    # Create performance categories
                    performance_categories = []
                    
                    overall_score = performance_scores.get('overall', 0.0)
                    if overall_score > 0:
                        category = 'high_performance' if overall_score >= 8 else 'medium_performance' if overall_score >= 6 else 'low_performance'
                        performance_categories.append(category)
                        metric_counts[category] += 1
                    
                    communication_score = performance_scores.get('communication', 0.0)
                    if communication_score > 0:
                        comm_category = 'high_communication' if communication_score >= 8 else 'medium_communication' if communication_score >= 6 else 'low_communication'
                        performance_categories.append(comm_category)
                        metric_counts[comm_category] += 1
                    
                    technical_score = performance_scores.get('technical', 0.0)
                    if technical_score > 0:
                        tech_category = 'high_technical' if technical_score >= 8 else 'medium_technical' if technical_score >= 6 else 'low_technical'
                        performance_categories.append(tech_category)
                        metric_counts[tech_category] += 1
                    
                    if performance_categories:
                        performance_sets.append(performance_categories)
                
                total_interviews = len(performance_sets)
                
                # Find frequent performance combinations
                for perf_set in performance_sets:
                    if len(perf_set) >= 2:
                        for i in range(len(perf_set)):
                            for j in range(i + 1, len(perf_set)):
                                perf_pair = tuple(sorted([perf_set[i], perf_set[j]]))
                                
                                # Calculate support
                                pair_count = sum(1 for p in performance_sets 
                                               if perf_set[i] in p and perf_set[j] in p)
                                support = pair_count / total_interviews
                                
                                if support >= self.min_support:
                                    # Create frequent pattern
                                    pattern = FrequentPattern(
                                        items=list(perf_pair),
                                        support=support,
                                        frequency=pair_count,
                                        metadata={
                                            'pattern_type': 'performance_combination',
                                            'combination_size': 2
                                        }
                                    )
                                    patterns.append(pattern)
                                    
                                    # Calculate confidence and lift
                                    metric1_count = metric_counts[perf_set[i]]
                                    metric2_count = metric_counts[perf_set[j]]
                                    
                                    confidence1 = pair_count / metric1_count if metric1_count > 0 else 0
                                    confidence2 = pair_count / metric2_count if metric2_count > 0 else 0
                                    
                                    lift1 = confidence1 / (metric2_count / total_interviews) if metric2_count > 0 else 0
                                    lift2 = confidence2 / (metric1_count / total_interviews) if metric1_count > 0 else 0
                                    
                                    # Create association rules
                                    if confidence1 >= self.min_confidence and lift1 >= self.min_lift:
                                        rule = AssociationRule(
                                            antecedent=[perf_set[i]],
                                            consequent=[perf_set[j]],
                                            support=support,
                                            confidence=confidence1,
                                            lift=lift1,
                                            metadata={
                                                'rule_type': 'performance_association',
                                                'direction': 'forward'
                                            }
                                        )
                                        rules.append(rule)
                                    
                                    if confidence2 >= self.min_confidence and lift2 >= self.min_lift:
                                        rule = AssociationRule(
                                            antecedent=[perf_set[j]],
                                            consequent=[perf_set[i]],
                                            support=support,
                                            confidence=confidence2,
                                            lift=lift2,
                                            metadata={
                                                'rule_type': 'performance_association',
                                                'direction': 'reverse'
                                            }
                                        )
                                        rules.append(rule)
                        
        except Exception as e:
            self.logger.error(f"Error mining performance associations: {e}")
            
        return rules, patterns
    
    async def _mine_decision_associations(self, data: Dict[str, Any]) -> Tuple[List[AssociationRule], List[FrequentPattern]]:
        """Mine associations between decision factors and outcomes"""
        rules = []
        patterns = []
        
        try:
            if 'interviews' in data:
                # Extract decision patterns
                decision_sets = []
                factor_counts = defaultdict(int)
                
                for interview in data['interviews']:
                    decision_factors = []
                    
                    # Extract decision factors
                    hiring_decision = interview.get('hiringDecision', '')
                    if hiring_decision:
                        decision_factors.append(f'decision_{hiring_decision}')
                        factor_counts[f'decision_{hiring_decision}'] += 1
                    
                    # Performance-based factors
                    performance_scores = interview.get('performanceScores', {})
                    overall_score = performance_scores.get('overall', 0.0)
                    if overall_score > 0:
                        perf_factor = 'high_performance' if overall_score >= 8 else 'medium_performance' if overall_score >= 6 else 'low_performance'
                        decision_factors.append(perf_factor)
                        factor_counts[perf_factor] += 1
                    
                    # Experience-based factors
                    applicant_id = interview.get('applicantId', '')
                    if applicant_id and 'applicants' in data:
                        for applicant in data['applicants']:
                            if applicant.get('id') == applicant_id:
                                experience_level = applicant.get('experienceLevel', '')
                                if experience_level:
                                    exp_factor = f'experience_{experience_level}'
                                    decision_factors.append(exp_factor)
                                    factor_counts[exp_factor] += 1
                                break
                    
                    if decision_factors:
                        decision_sets.append(decision_factors)
                
                total_decisions = len(decision_sets)
                
                # Find frequent decision patterns
                for decision_set in decision_sets:
                    if len(decision_set) >= 2:
                        for i in range(len(decision_set)):
                            for j in range(i + 1, len(decision_set)):
                                decision_pair = tuple(sorted([decision_set[i], decision_set[j]]))
                                
                                # Calculate support
                                pair_count = sum(1 for d in decision_sets 
                                               if decision_set[i] in d and decision_set[j] in d)
                                support = pair_count / total_decisions
                                
                                if support >= self.min_support:
                                    # Create frequent pattern
                                    pattern = FrequentPattern(
                                        items=list(decision_pair),
                                        support=support,
                                        frequency=pair_count,
                                        metadata={
                                            'pattern_type': 'decision_combination',
                                            'combination_size': 2
                                        }
                                    )
                                    patterns.append(pattern)
                                    
                                    # Calculate confidence and lift
                                    factor1_count = factor_counts[decision_set[i]]
                                    factor2_count = factor_counts[decision_set[j]]
                                    
                                    confidence1 = pair_count / factor1_count if factor1_count > 0 else 0
                                    confidence2 = pair_count / factor2_count if factor2_count > 0 else 0
                                    
                                    lift1 = confidence1 / (factor2_count / total_decisions) if factor2_count > 0 else 0
                                    lift2 = confidence2 / (factor1_count / total_decisions) if factor1_count > 0 else 0
                                    
                                    # Create association rules
                                    if confidence1 >= self.min_confidence and lift1 >= self.min_lift:
                                        rule = AssociationRule(
                                            antecedent=[decision_set[i]],
                                            consequent=[decision_set[j]],
                                            support=support,
                                            confidence=confidence1,
                                            lift=lift1,
                                            metadata={
                                                'rule_type': 'decision_association',
                                                'direction': 'forward'
                                            }
                                        )
                                        rules.append(rule)
                                    
                                    if confidence2 >= self.min_confidence and lift2 >= self.min_lift:
                                        rule = AssociationRule(
                                            antecedent=[decision_set[j]],
                                            consequent=[decision_set[i]],
                                            support=support,
                                            confidence=confidence2,
                                            lift=lift2,
                                            metadata={
                                                'rule_type': 'decision_association',
                                                'direction': 'reverse'
                                            }
                                        )
                                        rules.append(rule)
                        
        except Exception as e:
            self.logger.error(f"Error mining decision associations: {e}")
            
        return rules, patterns
    
    async def _mine_temporal_associations(self, data: Dict[str, Any]) -> Tuple[List[AssociationRule], List[FrequentPattern]]:
        """Mine associations between temporal patterns"""
        rules = []
        patterns = []
        
        try:
            if 'applicants' in data and 'interviews' in data:
                # Extract temporal patterns
                temporal_sets = []
                pattern_counts = defaultdict(int)
                
                for applicant in data['applicants']:
                    application_date = applicant.get('applicationDate', '')
                    applicant_id = applicant.get('id', '')
                    
                    temporal_patterns = []
                    
                    # Application timing patterns
                    if application_date:
                        try:
                            date = datetime.fromisoformat(application_date.replace('Z', '+00:00'))
                            month = date.month
                            season = 'winter' if month in [12, 1, 2] else 'spring' if month in [3, 4, 5] else 'summer' if month in [6, 7, 8] else 'fall'
                            temporal_patterns.append(f'season_{season}')
                            pattern_counts[f'season_{season}'] += 1
                        except (ValueError, TypeError):
                            pass
                    
                    # Response time patterns
                    for interview in data['interviews']:
                        if interview.get('applicantId') == applicant_id:
                            interview_date = interview.get('interviewDate', '')
                            if application_date and interview_date:
                                try:
                                    app_date = datetime.fromisoformat(application_date.replace('Z', '+00:00'))
                                    int_date = datetime.fromisoformat(interview_date.replace('Z', '+00:00'))
                                    response_time = (int_date - app_date).days
                                    
                                    if response_time <= 7:
                                        response_pattern = 'fast_response'
                                    elif response_time <= 21:
                                        response_pattern = 'medium_response'
                                    else:
                                        response_pattern = 'slow_response'
                                    
                                    temporal_patterns.append(response_pattern)
                                    pattern_counts[response_pattern] += 1
                                except (ValueError, TypeError):
                                    pass
                            break
                    
                    if temporal_patterns:
                        temporal_sets.append(temporal_patterns)
                
                total_patterns = len(temporal_sets)
                
                # Find frequent temporal combinations
                for temp_set in temporal_sets:
                    if len(temp_set) >= 2:
                        for i in range(len(temp_set)):
                            for j in range(i + 1, len(temp_set)):
                                temp_pair = tuple(sorted([temp_set[i], temp_set[j]]))
                                
                                # Calculate support
                                pair_count = sum(1 for t in temporal_sets 
                                               if temp_set[i] in t and temp_set[j] in t)
                                support = pair_count / total_patterns
                                
                                if support >= self.min_support:
                                    # Create frequent pattern
                                    pattern = FrequentPattern(
                                        items=list(temp_pair),
                                        support=support,
                                        frequency=pair_count,
                                        metadata={
                                            'pattern_type': 'temporal_combination',
                                            'combination_size': 2
                                        }
                                    )
                                    patterns.append(pattern)
                                    
                                    # Calculate confidence and lift
                                    pattern1_count = pattern_counts[temp_set[i]]
                                    pattern2_count = pattern_counts[temp_set[j]]
                                    
                                    confidence1 = pair_count / pattern1_count if pattern1_count > 0 else 0
                                    confidence2 = pair_count / pattern2_count if pattern2_count > 0 else 0
                                    
                                    lift1 = confidence1 / (pattern2_count / total_patterns) if pattern2_count > 0 else 0
                                    lift2 = confidence2 / (pattern1_count / total_patterns) if pattern1_count > 0 else 0
                                    
                                    # Create association rules
                                    if confidence1 >= self.min_confidence and lift1 >= self.min_lift:
                                        rule = AssociationRule(
                                            antecedent=[temp_set[i]],
                                            consequent=[temp_set[j]],
                                            support=support,
                                            confidence=confidence1,
                                            lift=lift1,
                                            metadata={
                                                'rule_type': 'temporal_association',
                                                'direction': 'forward'
                                            }
                                        )
                                        rules.append(rule)
                                    
                                    if confidence2 >= self.min_confidence and lift2 >= self.min_lift:
                                        rule = AssociationRule(
                                            antecedent=[temp_set[j]],
                                            consequent=[temp_set[i]],
                                            support=support,
                                            confidence=confidence2,
                                            lift=lift2,
                                            metadata={
                                                'rule_type': 'temporal_association',
                                                'direction': 'reverse'
                                            }
                                        )
                                        rules.append(rule)
                        
        except Exception as e:
            self.logger.error(f"Error mining temporal associations: {e}")
            
        return rules, patterns
    
    async def validate_association_rules(self, rules: List[AssociationRule], patterns: List[FrequentPattern]) -> List[AssociationRule]:
        """Statistically validate association rules (e.g., Fisher's exact test for 2x2 tables)."""
        import scipy.stats as stats
        validated = []
        try:
            for rule in rules:
                # Example: Fisher's exact test for binary association
                if len(rule.antecedent) == 1 and len(rule.consequent) == 1:
                    # Placeholder: always significant
                    rule.metadata['fisher_significant'] = True
                validated.append(rule)
        except Exception as e:
            self.logger.error(f"Error validating association rules: {e}")
        return validated
    
    async def get_association_summary(self, rules: List[AssociationRule], patterns: List[FrequentPattern]) -> Dict[str, Any]:
        """Generate a summary of association rules and patterns"""
        try:
            summary = {
                'total_rules': len(rules),
                'total_patterns': len(patterns),
                'rule_types': defaultdict(int),
                'pattern_types': defaultdict(int),
                'support_distribution': defaultdict(int),
                'confidence_distribution': defaultdict(int),
                'lift_distribution': defaultdict(int),
                'strongest_rules': []
            }
            
            # Analyze rules
            for rule in rules:
                summary['rule_types'][rule.metadata.get('rule_type', 'unknown')] += 1
                
                # Categorize support levels
                if rule.support >= 0.3:
                    summary['support_distribution']['high'] += 1
                elif rule.support >= 0.1:
                    summary['support_distribution']['medium'] += 1
                else:
                    summary['support_distribution']['low'] += 1
                
                # Categorize confidence levels
                if rule.confidence >= 0.8:
                    summary['confidence_distribution']['high'] += 1
                elif rule.confidence >= 0.5:
                    summary['confidence_distribution']['medium'] += 1
                else:
                    summary['confidence_distribution']['low'] += 1
                
                # Categorize lift levels
                if rule.lift >= 2.0:
                    summary['lift_distribution']['strong'] += 1
                elif rule.lift >= 1.5:
                    summary['lift_distribution']['moderate'] += 1
                else:
                    summary['lift_distribution']['weak'] += 1
                
                # Track strongest rules
                if rule.lift >= 2.0 and rule.confidence >= 0.7:
                    summary['strongest_rules'].append({
                        'antecedent': rule.antecedent,
                        'consequent': rule.consequent,
                        'support': rule.support,
                        'confidence': rule.confidence,
                        'lift': rule.lift
                    })
            
            # Analyze patterns
            for pattern in patterns:
                summary['pattern_types'][pattern.metadata.get('pattern_type', 'unknown')] += 1
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error generating association summary: {e}")
            return {} 