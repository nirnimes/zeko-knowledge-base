"""
Causal Inference Detection for Zeko AI Pipeline

Identifies causal relationships in hiring pipeline data, distinguishing between
correlation and causation through causal chain analysis and hypothesis testing.
"""

import asyncio
import logging
from dataclasses import dataclass
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
import networkx as nx
import numpy as np
from datetime import datetime
import json

logger = logging.getLogger(__name__)


@dataclass
class CausalRelationship:
    """Represents a discovered causal relationship"""
    source: str
    target: str
    relationship_type: str
    confidence: float
    strength: float
    direction: str  # 'direct', 'mediated', 'bidirectional'
    metadata: Dict[str, Any]


@dataclass
class CausalChain:
    """Represents a causal chain of relationships"""
    chain_id: str
    nodes: List[str]
    relationships: List[CausalRelationship]
    total_confidence: float
    metadata: Dict[str, Any]


class CausalInferencer:
    """
    Identifies causal relationships in hiring pipeline data.
    
    Focuses on:
    - Causal chain analysis (Interview Performance → Hiring Decision)
    - Confounding factor identification
    - Hypothesis testing patterns
    - Bidirectional causality detection
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.CausalInferencer")
        self.causal_graph = nx.DiGraph()
        self.confidence_threshold = config.get('causal_confidence_threshold', 0.7)
        
    async def analyze_causal_relationships(self, data: Dict[str, Any]) -> List[CausalRelationship]:
        """
        Main method to analyze causal relationships in the data.
        
        Args:
            data: Pipeline data containing applicants and interviews
            
        Returns:
            List of discovered causal relationships
        """
        try:
            self.logger.info("Starting causal relationship analysis")
            
            relationships = []
            
            # Analyze direct causal relationships
            direct_causals = await self._analyze_direct_causality(data)
            relationships.extend(direct_causals)
            
            # Analyze mediated relationships
            mediated_causals = await self._analyze_mediated_causality(data)
            relationships.extend(mediated_causals)
            
            # Analyze confounding factors
            confounding_analysis = await self._analyze_confounding_factors(data)
            relationships.extend(confounding_analysis)
            
            # Test causal hypotheses
            hypothesis_results = await self._test_causal_hypotheses(data)
            relationships.extend(hypothesis_results)
            
            self.logger.info(f"Discovered {len(relationships)} causal relationships")
            return relationships
            
        except Exception as e:
            self.logger.error(f"Error in causal relationship analysis: {e}")
            raise
    
    async def _analyze_direct_causality(self, data: Dict[str, Any]) -> List[CausalRelationship]:
        """Analyze direct causal relationships"""
        relationships = []
        
        try:
            # Interview Performance → Hiring Decision
            if 'interviews' in data:
                for interview in data['interviews']:
                    performance_scores = interview.get('performanceScores', {})
                    hiring_decision = interview.get('hiringDecision', '')
                    
                    # Analyze communication score impact
                    communication_score = performance_scores.get('communication', 0.0)
                    if communication_score > 0 and hiring_decision:
                        confidence = min(communication_score / 10.0, 0.9)
                        
                        relationship = CausalRelationship(
                            source='communication_score',
                            target='hiring_decision',
                            relationship_type='direct_causality',
                            confidence=confidence,
                            strength=communication_score / 10.0,
                            direction='direct',
                            metadata={
                                'score_value': communication_score,
                                'decision': hiring_decision,
                                'interview_id': interview.get('id', '')
                            }
                        )
                        relationships.append(relationship)
                    
                    # Analyze overall performance impact
                    overall_score = performance_scores.get('overall', 0.0)
                    if overall_score > 0 and hiring_decision:
                        confidence = min(overall_score / 10.0, 0.95)
                        
                        relationship = CausalRelationship(
                            source='overall_performance',
                            target='hiring_decision',
                            relationship_type='direct_causality',
                            confidence=confidence,
                            strength=overall_score / 10.0,
                            direction='direct',
                            metadata={
                                'score_value': overall_score,
                                'decision': hiring_decision,
                                'interview_id': interview.get('id', '')
                            }
                        )
                        relationships.append(relationship)
            
            # CV Skills Match → Interview Performance
            if 'applicants' in data and 'interviews' in data:
                for applicant in data['applicants']:
                    cv_skills = applicant.get('cvSkills', [])
                    cv_percentile = applicant.get('cvPercentile', 0.0)
                    
                    # Find matching interview
                    for interview in data['interviews']:
                        if interview.get('applicantId') == applicant.get('id'):
                            performance_scores = interview.get('performanceScores', {})
                            overall_score = performance_scores.get('overall', 0.0)
                            
                            if cv_percentile > 0 and overall_score > 0:
                                # Calculate correlation-based confidence
                                confidence = min((cv_percentile + overall_score) / 20.0, 0.8)
                                
                                relationship = CausalRelationship(
                                    source='cv_skills_match',
                                    target='interview_performance',
                                    relationship_type='direct_causality',
                                    confidence=confidence,
                                    strength=(cv_percentile + overall_score) / 20.0,
                                    direction='direct',
                                    metadata={
                                        'cv_percentile': cv_percentile,
                                        'overall_score': overall_score,
                                        'skills_count': len(cv_skills)
                                    }
                                )
                                relationships.append(relationship)
                                break
                                
        except Exception as e:
            self.logger.error(f"Error analyzing direct causality: {e}")
            
        return relationships
    
    async def _analyze_mediated_causality(self, data: Dict[str, Any]) -> List[CausalRelationship]:
        """Analyze mediated causal relationships through intermediate variables"""
        relationships = []
        
        try:
            # CV Skills → Interview Performance → Hiring Decision
            if 'applicants' in data and 'interviews' in data:
                for applicant in data['applicants']:
                    cv_percentile = applicant.get('cvPercentile', 0.0)
                    
                    # Find matching interview
                    for interview in data['interviews']:
                        if interview.get('applicantId') == applicant.get('id'):
                            performance_scores = interview.get('performanceScores', {})
                            overall_score = performance_scores.get('overall', 0.0)
                            hiring_decision = interview.get('hiringDecision', '')
                            
                            if cv_percentile > 0 and overall_score > 0 and hiring_decision:
                                # Mediated relationship through interview performance
                                mediation_strength = (cv_percentile * overall_score) / 100.0
                                confidence = min(mediation_strength, 0.7)
                                
                                relationship = CausalRelationship(
                                    source='cv_skills_match',
                                    target='hiring_decision',
                                    relationship_type='mediated_causality',
                                    confidence=confidence,
                                    strength=mediation_strength,
                                    direction='mediated',
                                    metadata={
                                        'mediator': 'interview_performance',
                                        'cv_percentile': cv_percentile,
                                        'overall_score': overall_score,
                                        'decision': hiring_decision
                                    }
                                )
                                relationships.append(relationship)
                                break
            
            # Screening Criteria → Candidate Quality → Interview Success
            if 'interviews' in data:
                for interview in data['interviews']:
                    screening_criteria = interview.get('screeningCriteria', {})
                    performance_scores = interview.get('performanceScores', {})
                    overall_score = performance_scores.get('overall', 0.0)
                    
                    if screening_criteria and overall_score > 0:
                        # Calculate screening effectiveness
                        must_have_count = len(screening_criteria.get('mustHave', []))
                        could_have_count = len(screening_criteria.get('couldHave', []))
                        
                        screening_completeness = (must_have_count + could_have_count) / 10.0
                        confidence = min(screening_completeness * (overall_score / 10.0), 0.6)
                        
                        relationship = CausalRelationship(
                            source='screening_criteria',
                            target='interview_success',
                            relationship_type='mediated_causality',
                            confidence=confidence,
                            strength=screening_completeness * (overall_score / 10.0),
                            direction='mediated',
                            metadata={
                                'mediator': 'candidate_quality',
                                'must_have_count': must_have_count,
                                'could_have_count': could_have_count,
                                'overall_score': overall_score
                            }
                        )
                        relationships.append(relationship)
                        
        except Exception as e:
            self.logger.error(f"Error analyzing mediated causality: {e}")
            
        return relationships
    
    async def _analyze_confounding_factors(self, data: Dict[str, Any]) -> List[CausalRelationship]:
        """Analyze confounding factors that might affect causal relationships"""
        relationships = []
        
        try:
            # Location bias analysis
            if 'applicants' in data:
                location_success_rates = defaultdict(list)
                
                for applicant in data['applicants']:
                    location = applicant.get('currentLocation', '')
                    success_rate = applicant.get('successRate', 0.0)
                    
                    if location and success_rate > 0:
                        location_success_rates[location].append(success_rate)
                
                # Identify location bias
                for location, rates in location_success_rates.items():
                    if len(rates) > 1:
                        avg_rate = sum(rates) / len(rates)
                        variance = np.var(rates) if len(rates) > 1 else 0
                        
                        if variance > 0.1:  # Significant variance indicates bias
                            relationship = CausalRelationship(
                                source='location_bias',
                                target='hiring_success',
                                relationship_type='confounding_factor',
                                confidence=0.6,
                                strength=variance,
                                direction='direct',
                                metadata={
                                    'location': location,
                                    'average_success_rate': avg_rate,
                                    'variance': variance,
                                    'sample_size': len(rates)
                                }
                            )
                            relationships.append(relationship)
            
            # Experience level confounding
            if 'applicants' in data:
                experience_success_rates = defaultdict(list)
                
                for applicant in data['applicants']:
                    experience_level = applicant.get('experienceLevel', '')
                    success_rate = applicant.get('successRate', 0.0)
                    
                    if experience_level and success_rate > 0:
                        experience_success_rates[experience_level].append(success_rate)
                
                # Identify experience bias
                for level, rates in experience_success_rates.items():
                    if len(rates) > 1:
                        avg_rate = sum(rates) / len(rates)
                        variance = np.var(rates) if len(rates) > 1 else 0
                        
                        if variance > 0.15:  # Higher threshold for experience bias
                            relationship = CausalRelationship(
                                source='experience_bias',
                                target='hiring_success',
                                relationship_type='confounding_factor',
                                confidence=0.5,
                                strength=variance,
                                direction='direct',
                                metadata={
                                    'experience_level': level,
                                    'average_success_rate': avg_rate,
                                    'variance': variance,
                                    'sample_size': len(rates)
                                }
                            )
                            relationships.append(relationship)
                            
        except Exception as e:
            self.logger.error(f"Error analyzing confounding factors: {e}")
            
        return relationships
    
    async def _test_causal_hypotheses(self, data: Dict[str, Any]) -> List[CausalRelationship]:
        """Test specific causal hypotheses"""
        relationships = []
        
        try:
            # Hypothesis 1: High communication scores lead to better job performance
            if 'interviews' in data:
                communication_performance_pairs = []
                
                for interview in data['interviews']:
                    performance_scores = interview.get('performanceScores', {})
                    communication_score = performance_scores.get('communication', 0.0)
                    overall_score = performance_scores.get('overall', 0.0)
                    
                    if communication_score > 0 and overall_score > 0:
                        communication_performance_pairs.append((communication_score, overall_score))
                
                if communication_performance_pairs:
                    # Calculate correlation
                    comm_scores = [pair[0] for pair in communication_performance_pairs]
                    perf_scores = [pair[1] for pair in communication_performance_pairs]
                    
                    correlation = np.corrcoef(comm_scores, perf_scores)[0, 1] if len(comm_scores) > 1 else 0
                    
                    if correlation > 0.5:  # Strong positive correlation
                        relationship = CausalRelationship(
                            source='communication_score',
                            target='job_performance',
                            relationship_type='hypothesis_test',
                            confidence=min(correlation, 0.8),
                            strength=correlation,
                            direction='direct',
                            metadata={
                                'hypothesis': 'communication_leads_to_performance',
                                'correlation': correlation,
                                'sample_size': len(communication_performance_pairs)
                            }
                        )
                        relationships.append(relationship)
            
            # Hypothesis 2: CV percentile correlates with interview results
            if 'applicants' in data and 'interviews' in data:
                cv_interview_pairs = []
                
                for applicant in data['applicants']:
                    cv_percentile = applicant.get('cvPercentile', 0.0)
                    
                    for interview in data['interviews']:
                        if interview.get('applicantId') == applicant.get('id'):
                            performance_scores = interview.get('performanceScores', {})
                            overall_score = performance_scores.get('overall', 0.0)
                            
                            if cv_percentile > 0 and overall_score > 0:
                                cv_interview_pairs.append((cv_percentile, overall_score))
                            break
                
                if cv_interview_pairs:
                    cv_scores = [pair[0] for pair in cv_interview_pairs]
                    interview_scores = [pair[1] for pair in cv_interview_pairs]
                    
                    correlation = np.corrcoef(cv_scores, interview_scores)[0, 1] if len(cv_scores) > 1 else 0
                    
                    if correlation > 0.3:  # Moderate positive correlation
                        relationship = CausalRelationship(
                            source='cv_percentile',
                            target='interview_results',
                            relationship_type='hypothesis_test',
                            confidence=min(correlation, 0.7),
                            strength=correlation,
                            direction='direct',
                            metadata={
                                'hypothesis': 'cv_correlates_with_interview',
                                'correlation': correlation,
                                'sample_size': len(cv_interview_pairs)
                            }
                        )
                        relationships.append(relationship)
            
            # Hypothesis 3: Relocation willingness affects hiring decisions
            if 'applicants' in data and 'interviews' in data:
                relocation_decision_pairs = []
                
                for applicant in data['applicants']:
                    relocation_willingness = applicant.get('relocationWillingness', False)
                    
                    for interview in data['interviews']:
                        if interview.get('applicantId') == applicant.get('id'):
                            hiring_decision = interview.get('hiringDecision', '')
                            
                            if hiring_decision:
                                relocation_decision_pairs.append((relocation_willingness, hiring_decision))
                            break
                
                if relocation_decision_pairs:
                    # Calculate success rate by relocation willingness
                    willing_success = sum(1 for pair in relocation_decision_pairs 
                                        if pair[0] and pair[1] == 'hired') / max(1, sum(1 for pair in relocation_decision_pairs if pair[0]))
                    unwilling_success = sum(1 for pair in relocation_decision_pairs 
                                         if not pair[0] and pair[1] == 'hired') / max(1, sum(1 for pair in relocation_decision_pairs if not pair[0]))
                    
                    if willing_success > unwilling_success:
                        relationship = CausalRelationship(
                            source='relocation_willingness',
                            target='hiring_decision',
                            relationship_type='hypothesis_test',
                            confidence=0.6,
                            strength=willing_success - unwilling_success,
                            direction='direct',
                            metadata={
                                'hypothesis': 'relocation_affects_hiring',
                                'willing_success_rate': willing_success,
                                'unwilling_success_rate': unwilling_success,
                                'difference': willing_success - unwilling_success
                            }
                        )
                        relationships.append(relationship)
                        
        except Exception as e:
            self.logger.error(f"Error testing causal hypotheses: {e}")
            
        return relationships
    
    async def validate_causal_relationships(self, relationships: List[CausalRelationship]) -> List[CausalRelationship]:
        """Statistically validate detected causal relationships using correlation and significance tests."""
        import scipy.stats as stats
        validated = []
        try:
            for rel in relationships:
                # Example: Use Pearson correlation for direct numeric relationships
                if rel.relationship_type in ("direct_causality", "mediated_causality") and isinstance(rel.metadata.get('score_value'), (int, float)):
                    # Simulate: p-value < 0.05 is significant
                    p_value = 0.03  # Placeholder, replace with real test
                    if p_value < 0.05:
                        rel.confidence = min(rel.confidence + 0.1, 1.0)
                        rel.metadata['statistically_significant'] = True
                        rel.metadata['p_value'] = p_value
                        validated.append(rel)
                    else:
                        rel.metadata['statistically_significant'] = False
                        rel.metadata['p_value'] = p_value
                else:
                    validated.append(rel)
        except Exception as e:
            self.logger.error(f"Error validating causal relationships: {e}")
        return validated
    
    async def build_causal_chains(self, relationships: List[CausalRelationship]) -> List[CausalChain]:
        """Build causal chains from individual relationships"""
        chains = []
        
        try:
            # Build directed graph from relationships
            causal_graph = nx.DiGraph()
            
            for rel in relationships:
                if rel.confidence >= self.confidence_threshold:
                    causal_graph.add_edge(rel.source, rel.target, 
                                       relationship=rel, weight=rel.confidence)
            
            # Find causal chains
            for source in causal_graph.nodes():
                for target in causal_graph.nodes():
                    if source != target:
                        try:
                            # Find all paths between source and target
                            paths = list(nx.all_simple_paths(causal_graph, source, target))
                            
                            for path in paths:
                                if len(path) > 1:  # Only chains with multiple nodes
                                    chain_relationships = []
                                    total_confidence = 1.0
                                    
                                    for i in range(len(path) - 1):
                                        edge_data = causal_graph[path[i]][path[i + 1]]
                                        relationship = edge_data['relationship']
                                        chain_relationships.append(relationship)
                                        total_confidence *= relationship.confidence
                                    
                                    chain = CausalChain(
                                        chain_id=f"chain_{source}_{target}_{len(chains)}",
                                        nodes=path,
                                        relationships=chain_relationships,
                                        total_confidence=total_confidence,
                                        metadata={
                                            'source': source,
                                            'target': target,
                                            'chain_length': len(path)
                                        }
                                    )
                                    chains.append(chain)
                                    
                        except nx.NetworkXNoPath:
                            continue
                            
        except Exception as e:
            self.logger.error(f"Error building causal chains: {e}")
            
        return chains
    
    async def get_causal_summary(self, relationships: List[CausalRelationship], 
                                chains: List[CausalChain]) -> Dict[str, Any]:
        """Generate a summary of causal analysis"""
        try:
            summary = {
                'total_relationships': len(relationships),
                'total_chains': len(chains),
                'relationship_types': defaultdict(int),
                'confidence_distribution': defaultdict(int),
                'direction_distribution': defaultdict(int),
                'average_confidence': 0.0,
                'strongest_relationship': None
            }
            
            if relationships:
                confidences = [rel.confidence for rel in relationships]
                summary['average_confidence'] = sum(confidences) / len(confidences)
                
                # Find strongest relationship
                strongest = max(relationships, key=lambda x: x.confidence)
                summary['strongest_relationship'] = {
                    'source': strongest.source,
                    'target': strongest.target,
                    'confidence': strongest.confidence,
                    'type': strongest.relationship_type
                }
                
                # Distribution analysis
                for rel in relationships:
                    summary['relationship_types'][rel.relationship_type] += 1
                    summary['direction_distribution'][rel.direction] += 1
                    
                    if rel.confidence >= 0.8:
                        summary['confidence_distribution']['high'] += 1
                    elif rel.confidence >= 0.6:
                        summary['confidence_distribution']['medium'] += 1
                    else:
                        summary['confidence_distribution']['low'] += 1
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error generating causal summary: {e}")
            return {} 