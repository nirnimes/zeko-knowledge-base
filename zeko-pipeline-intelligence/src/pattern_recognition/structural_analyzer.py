"""
Structural Pattern Analyzer for Zeko AI Pipeline

Analyzes structural relationships, hierarchical patterns, and spatial relationships
in hiring pipeline data to identify organizational and structural dependencies.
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
class StructuralPattern:
    """Represents a discovered structural pattern"""
    pattern_type: str
    confidence: float
    entities: List[str]
    relationships: List[Dict[str, Any]]
    metadata: Dict[str, Any]


@dataclass
class HierarchicalStructure:
    """Represents a hierarchical structure"""
    root: str
    levels: List[List[str]]
    relationships: List[Tuple[str, str, str]]
    metadata: Dict[str, Any]


class StructuralAnalyzer:
    """
    Analyzes structural relationships and hierarchical patterns in hiring pipeline data.
    
    Focuses on:
    - Hierarchical structures (locations, requirements, experience levels)
    - Syntactic patterns (skills, competencies, grammatical patterns)
    - Spatial relationships (geographic clustering, location-based patterns)
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.StructuralAnalyzer")
        self.patterns_cache = {}
        
    async def analyze_structural_patterns(self, data: Dict[str, Any]) -> List[StructuralPattern]:
        """
        Main method to analyze structural patterns in the data.
        
        Args:
            data: Pipeline data containing applicants and interviews
            
        Returns:
            List of discovered structural patterns
        """
        try:
            self.logger.info("Starting structural pattern analysis")
            
            patterns = []
            
            # Analyze hierarchical structures
            hierarchical_patterns = await self._analyze_hierarchical_structures(data)
            patterns.extend(hierarchical_patterns)
            
            # Analyze syntactic patterns
            syntactic_patterns = await self._analyze_syntactic_patterns(data)
            patterns.extend(syntactic_patterns)
            
            # Analyze spatial relationships
            spatial_patterns = await self._analyze_spatial_relationships(data)
            patterns.extend(spatial_patterns)
            
            self.logger.info(f"Discovered {len(patterns)} structural patterns")
            return patterns
            
        except Exception as e:
            self.logger.error(f"Error in structural pattern analysis: {e}")
            raise
    
    async def _analyze_hierarchical_structures(self, data: Dict[str, Any]) -> List[StructuralPattern]:
        """Analyze hierarchical structures in the data"""
        patterns = []
        
        try:
            # Location hierarchies
            location_patterns = await self._extract_location_hierarchies(data)
            patterns.extend(location_patterns)
            
            # Screening requirement hierarchies
            screening_patterns = await self._extract_screening_hierarchies(data)
            patterns.extend(screening_patterns)
            
            # Experience level hierarchies
            experience_patterns = await self._extract_experience_hierarchies(data)
            patterns.extend(experience_patterns)
            
        except Exception as e:
            self.logger.error(f"Error analyzing hierarchical structures: {e}")
            
        return patterns
    
    async def _extract_location_hierarchies(self, data: Dict[str, Any]) -> List[StructuralPattern]:
        """Extract location-based hierarchical patterns"""
        patterns = []
        
        try:
            location_graph = nx.DiGraph()
            
            # Process applicant data
            if 'applicants' in data:
                for applicant in data['applicants']:
                    current_location = applicant.get('currentLocation', '')
                    permanent_location = applicant.get('permanentLocation', '')
                    
                    if current_location and permanent_location:
                        location_graph.add_edge(current_location, permanent_location, 
                                            type='location_transition')
                        
                        # Add success rate as edge weight
                        success_rate = applicant.get('successRate', 0.0)
                        location_graph[current_location][permanent_location]['success_rate'] = success_rate
            
            # Find hierarchical patterns
            for node in location_graph.nodes():
                successors = list(location_graph.successors(node))
                if successors:
                    pattern = StructuralPattern(
                        pattern_type="location_hierarchy",
                        confidence=0.8,
                        entities=[node] + successors,
                        relationships=[
                            {
                                'source': node,
                                'target': successor,
                                'type': 'location_transition',
                                'success_rate': location_graph[node][successor].get('success_rate', 0.0)
                            }
                            for successor in successors
                        ],
                        metadata={
                            'hierarchy_type': 'location_transition',
                            'node_count': len(successors) + 1
                        }
                    )
                    patterns.append(pattern)
                    
        except Exception as e:
            self.logger.error(f"Error extracting location hierarchies: {e}")
            
        return patterns
    
    async def _extract_screening_hierarchies(self, data: Dict[str, Any]) -> List[StructuralPattern]:
        """Extract screening requirement hierarchical patterns"""
        patterns = []
        
        try:
            screening_graph = nx.DiGraph()
            
            # Process interview data
            if 'interviews' in data:
                for interview in data['interviews']:
                    screening_criteria = interview.get('screeningCriteria', {})
                    
                    # Extract must-have vs could-have requirements
                    must_have = screening_criteria.get('mustHave', [])
                    could_have = screening_criteria.get('couldHave', [])
                    red_flags = screening_criteria.get('redFlags', [])
                    
                    # Create hierarchical relationships
                    for requirement in must_have:
                        screening_graph.add_node(requirement, level='must_have', priority=1)
                        
                    for requirement in could_have:
                        screening_graph.add_node(requirement, level='could_have', priority=2)
                        
                    for requirement in red_flags:
                        screening_graph.add_node(requirement, level='red_flag', priority=3)
                    
                    # Add hierarchical edges
                    for must_req in must_have:
                        for could_req in could_have:
                            screening_graph.add_edge(must_req, could_req, type='requirement_hierarchy')
            
            # Extract hierarchical patterns
            for node in screening_graph.nodes():
                predecessors = list(screening_graph.predecessors(node))
                successors = list(screening_graph.successors(node))
                
                if predecessors or successors:
                    pattern = StructuralPattern(
                        pattern_type="screening_hierarchy",
                        confidence=0.7,
                        entities=[node] + predecessors + successors,
                        relationships=[
                            {
                                'source': pred,
                                'target': node,
                                'type': 'requirement_hierarchy',
                                'level': screening_graph.nodes[pred].get('level', 'unknown')
                            }
                            for pred in predecessors
                        ] + [
                            {
                                'source': node,
                                'target': succ,
                                'type': 'requirement_hierarchy',
                                'level': screening_graph.nodes[succ].get('level', 'unknown')
                            }
                            for succ in successors
                        ],
                        metadata={
                            'hierarchy_type': 'screening_requirements',
                            'node_level': screening_graph.nodes[node].get('level', 'unknown'),
                            'priority': screening_graph.nodes[node].get('priority', 0)
                        }
                    )
                    patterns.append(pattern)
                    
        except Exception as e:
            self.logger.error(f"Error extracting screening hierarchies: {e}")
            
        return patterns
    
    async def _extract_experience_hierarchies(self, data: Dict[str, Any]) -> List[StructuralPattern]:
        """Extract experience level hierarchical patterns"""
        patterns = []
        
        try:
            experience_graph = nx.DiGraph()
            
            # Process applicant data
            if 'applicants' in data:
                for applicant in data['applicants']:
                    experience_level = applicant.get('experienceLevel', '')
                    years_of_experience = applicant.get('yearsOfExperience', 0)
                    
                    if experience_level:
                        # Create experience hierarchy
                        if years_of_experience < 2:
                            level = 'junior'
                        elif years_of_experience < 5:
                            level = 'mid'
                        else:
                            level = 'senior'
                            
                        experience_graph.add_node(applicant.get('id', ''), 
                                               level=level, 
                                               years=years_of_experience)
                        
                        # Add hierarchical relationships
                        if level == 'junior':
                            experience_graph.add_edge('junior', 'mid', type='experience_progression')
                        elif level == 'mid':
                            experience_graph.add_edge('mid', 'senior', type='experience_progression')
            
            # Extract patterns
            for node in experience_graph.nodes():
                if experience_graph.nodes[node].get('level'):
                    successors = list(experience_graph.successors(node))
                    if successors:
                        pattern = StructuralPattern(
                            pattern_type="experience_hierarchy",
                            confidence=0.9,
                            entities=[node] + successors,
                            relationships=[
                                {
                                    'source': node,
                                    'target': succ,
                                    'type': 'experience_progression',
                                    'level': experience_graph.nodes[node].get('level', 'unknown')
                                }
                                for succ in successors
                            ],
                            metadata={
                                'hierarchy_type': 'experience_levels',
                                'current_level': experience_graph.nodes[node].get('level', 'unknown'),
                                'years_experience': experience_graph.nodes[node].get('years', 0)
                            }
                        )
                        patterns.append(pattern)
                        
        except Exception as e:
            self.logger.error(f"Error extracting experience hierarchies: {e}")
            
        return patterns
    
    async def _analyze_syntactic_patterns(self, data: Dict[str, Any]) -> List[StructuralPattern]:
        """Analyze syntactic patterns in the data"""
        patterns = []
        
        try:
            # Parse CV skills into categories
            skill_patterns = await self._extract_skill_categories(data)
            patterns.extend(skill_patterns)
            
            # Extract competency frameworks
            competency_patterns = await self._extract_competency_frameworks(data)
            patterns.extend(competency_patterns)
            
        except Exception as e:
            self.logger.error(f"Error analyzing syntactic patterns: {e}")
            
        return patterns
    
    async def _extract_skill_categories(self, data: Dict[str, Any]) -> List[StructuralPattern]:
        """Extract and categorize skills from CV data"""
        patterns = []
        
        try:
            technical_skills = set()
            soft_skills = set()
            
            # Process applicant data
            if 'applicants' in data:
                for applicant in data['applicants']:
                    cv_skills = applicant.get('cvSkills', [])
                    
                    for skill in cv_skills:
                        # Categorize skills (simplified logic)
                        if any(tech_keyword in skill.lower() for tech_keyword in 
                               ['python', 'java', 'javascript', 'sql', 'react', 'node', 'aws', 'docker']):
                            technical_skills.add(skill)
                        else:
                            soft_skills.add(skill)
            
            if technical_skills or soft_skills:
                pattern = StructuralPattern(
                    pattern_type="skill_categorization",
                    confidence=0.8,
                    entities=list(technical_skills) + list(soft_skills),
                    relationships=[
                        {
                            'source': skill,
                            'target': 'technical_skills',
                            'type': 'skill_category',
                            'category': 'technical'
                        }
                        for skill in technical_skills
                    ] + [
                        {
                            'source': skill,
                            'target': 'soft_skills',
                            'type': 'skill_category',
                            'category': 'soft'
                        }
                        for skill in soft_skills
                    ],
                    metadata={
                        'technical_skills_count': len(technical_skills),
                        'soft_skills_count': len(soft_skills),
                        'total_skills': len(technical_skills) + len(soft_skills)
                    }
                )
                patterns.append(pattern)
                
        except Exception as e:
            self.logger.error(f"Error extracting skill categories: {e}")
            
        return patterns
    
    async def _extract_competency_frameworks(self, data: Dict[str, Any]) -> List[StructuralPattern]:
        """Extract competency frameworks from job requirements"""
        patterns = []
        
        try:
            competency_graph = nx.DiGraph()
            
            # Process interview data for job requirements
            if 'interviews' in data:
                for interview in data['interviews']:
                    job_requirements = interview.get('jobRequirements', {})
                    
                    # Extract competency areas
                    technical_competencies = job_requirements.get('technical', [])
                    behavioral_competencies = job_requirements.get('behavioral', [])
                    leadership_competencies = job_requirements.get('leadership', [])
                    
                    # Create competency framework
                    for competency in technical_competencies:
                        competency_graph.add_node(competency, type='technical')
                        
                    for competency in behavioral_competencies:
                        competency_graph.add_node(competency, type='behavioral')
                        
                    for competency in leadership_competencies:
                        competency_graph.add_node(competency, type='leadership')
            
            # Extract patterns
            if competency_graph.nodes():
                pattern = StructuralPattern(
                    pattern_type="competency_framework",
                    confidence=0.7,
                    entities=list(competency_graph.nodes()),
                    relationships=[
                        {
                            'source': competency,
                            'target': competency_graph.nodes[competency]['type'],
                            'type': 'competency_category',
                            'category': competency_graph.nodes[competency]['type']
                        }
                        for competency in competency_graph.nodes()
                    ],
                    metadata={
                        'framework_type': 'job_competencies',
                        'total_competencies': len(competency_graph.nodes()),
                        'categories': list(set(competency_graph.nodes[node]['type'] 
                                            for node in competency_graph.nodes()))
                    }
                )
                patterns.append(pattern)
                
        except Exception as e:
            self.logger.error(f"Error extracting competency frameworks: {e}")
            
        return patterns
    
    async def _analyze_spatial_relationships(self, data: Dict[str, Any]) -> List[StructuralPattern]:
        """Analyze spatial relationships and geographic patterns"""
        patterns = []
        
        try:
            # Geographic clustering analysis
            location_clusters = defaultdict(list)
            
            # Process applicant data
            if 'applicants' in data:
                for applicant in data['applicants']:
                    location = applicant.get('currentLocation', '')
                    success_rate = applicant.get('successRate', 0.0)
                    
                    if location:
                        location_clusters[location].append({
                            'applicant_id': applicant.get('id', ''),
                            'success_rate': success_rate,
                            'experience_level': applicant.get('experienceLevel', '')
                        })
            
            # Create spatial patterns
            for location, applicants in location_clusters.items():
                if len(applicants) > 1:  # Only clusters with multiple applicants
                    avg_success_rate = sum(app['success_rate'] for app in applicants) / len(applicants)
                    
                    pattern = StructuralPattern(
                        pattern_type="geographic_cluster",
                        confidence=0.6,
                        entities=[location] + [app['applicant_id'] for app in applicants],
                        relationships=[
                            {
                                'source': app['applicant_id'],
                                'target': location,
                                'type': 'location_based',
                                'success_rate': app['success_rate']
                            }
                            for app in applicants
                        ],
                        metadata={
                            'cluster_location': location,
                            'applicant_count': len(applicants),
                            'average_success_rate': avg_success_rate,
                            'experience_levels': list(set(app['experience_level'] for app in applicants))
                        }
                    )
                    patterns.append(pattern)
                    
        except Exception as e:
            self.logger.error(f"Error analyzing spatial relationships: {e}")
            
        return patterns
    
    async def validate_structural_patterns(self, patterns: List[StructuralPattern]) -> List[StructuralPattern]:
        """Statistically validate detected structural patterns (e.g., chi-squared for clusters)."""
        import scipy.stats as stats
        validated = []
        try:
            for pattern in patterns:
                if pattern.pattern_type == "geographic_cluster":
                    # Example: chi-squared test for location distribution
                    observed = [rel['success_rate'] for rel in pattern.relationships]
                    expected = [sum(observed)/len(observed)] * len(observed)
                    chi2, p = stats.chisquare(observed, expected)
                    pattern.metadata['chi2'] = chi2
                    pattern.metadata['p_value'] = p
                    pattern.metadata['statistically_significant'] = p < 0.05
                validated.append(pattern)
        except Exception as e:
            self.logger.error(f"Error validating structural patterns: {e}")
        return validated
    
    async def get_structural_summary(self, patterns: List[StructuralPattern]) -> Dict[str, Any]:
        """Generate a summary of structural patterns"""
        try:
            summary = {
                'total_patterns': len(patterns),
                'pattern_types': defaultdict(int),
                'entities_count': 0,
                'relationships_count': 0,
                'confidence_distribution': defaultdict(int)
            }
            
            for pattern in patterns:
                summary['pattern_types'][pattern.pattern_type] += 1
                summary['entities_count'] += len(pattern.entities)
                summary['relationships_count'] += len(pattern.relationships)
                
                # Categorize confidence levels
                if pattern.confidence >= 0.8:
                    summary['confidence_distribution']['high'] += 1
                elif pattern.confidence >= 0.6:
                    summary['confidence_distribution']['medium'] += 1
                else:
                    summary['confidence_distribution']['low'] += 1
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error generating structural summary: {e}")
            return {} 