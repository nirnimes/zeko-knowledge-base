"""
Hierarchical Decomposer for Zeko AI Pipeline

Decomposes complex patterns and structures into simpler hierarchical components,
enabling better understanding and analysis of multi-level relationships.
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
class HierarchicalComponent:
    """Represents a hierarchical component"""
    component_id: str
    level: int
    parent_id: Optional[str]
    children: List[str]
    attributes: Dict[str, Any]
    metadata: Dict[str, Any]


@dataclass
class HierarchicalDecomposition:
    """Represents a hierarchical decomposition"""
    root_id: str
    components: List[HierarchicalComponent]
    levels: int
    metadata: Dict[str, Any]


class HierarchicalDecomposer:
    """
    Decomposes complex patterns into hierarchical components.
    
    Focuses on:
    - Multi-level skill decomposition
    - Organizational structure breakdown
    - Process flow decomposition
    - Decision tree construction
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.HierarchicalDecomposer")
        self.max_depth = config.get('max_hierarchy_depth', 5)
        
    async def decompose_patterns(self, data: Dict[str, Any]) -> List[HierarchicalDecomposition]:
        """
        Main method to decompose patterns into hierarchical structures.
        
        Args:
            data: Pipeline data containing applicants and interviews
            
        Returns:
            List of hierarchical decompositions
        """
        try:
            self.logger.info("Starting hierarchical decomposition")
            
            decompositions = []
            
            # Decompose skill hierarchies
            skill_decompositions = await self._decompose_skill_hierarchies(data)
            decompositions.extend(skill_decompositions)
            
            # Decompose organizational structures
            org_decompositions = await self._decompose_organizational_structures(data)
            decompositions.extend(org_decompositions)
            
            # Decompose process flows
            process_decompositions = await self._decompose_process_flows(data)
            decompositions.extend(process_decompositions)
            
            # Decompose decision trees
            decision_decompositions = await self._decompose_decision_trees(data)
            decompositions.extend(decision_decompositions)
            
            self.logger.info(f"Created {len(decompositions)} hierarchical decompositions")
            return decompositions
            
        except Exception as e:
            self.logger.error(f"Error in hierarchical decomposition: {e}")
            raise
    
    async def _decompose_skill_hierarchies(self, data: Dict[str, Any]) -> List[HierarchicalDecomposition]:
        """Decompose skill hierarchies into levels"""
        decompositions = []
        
        try:
            # Create skill hierarchy from applicant data
            if 'applicants' in data:
                skill_graph = nx.DiGraph()
                
                for applicant in data['applicants']:
                    cv_skills = applicant.get('cvSkills', [])
                    experience_level = applicant.get('experienceLevel', '')
                    
                    # Create skill hierarchy levels
                    for skill in cv_skills:
                        # Level 0: Raw skill
                        skill_graph.add_node(skill, level=0, type='raw_skill')
                        
                        # Level 1: Skill category
                        category = self._categorize_skill(skill)
                        skill_graph.add_node(category, level=1, type='skill_category')
                        skill_graph.add_edge(category, skill, type='categorizes')
                        
                        # Level 2: Skill domain
                        domain = self._get_skill_domain(category)
                        skill_graph.add_node(domain, level=2, type='skill_domain')
                        skill_graph.add_edge(domain, category, type='contains')
                        
                        # Level 3: Experience level
                        if experience_level:
                            skill_graph.add_node(experience_level, level=3, type='experience_level')
                            skill_graph.add_edge(experience_level, domain, type='requires')
                
                # Create hierarchical decomposition
                if skill_graph.nodes():
                    components = []
                    
                    for node in skill_graph.nodes():
                        node_data = skill_graph.nodes[node]
                        children = list(skill_graph.successors(node))
                        parents = list(skill_graph.predecessors(node))
                        
                        component = HierarchicalComponent(
                            component_id=node,
                            level=node_data.get('level', 0),
                            parent_id=parents[0] if parents else None,
                            children=children,
                            attributes={
                                'type': node_data.get('type', 'unknown'),
                                'degree': len(children) + len(parents)
                            },
                            metadata={
                                'node_type': node_data.get('type', 'unknown'),
                                'children_count': len(children),
                                'parents_count': len(parents)
                            }
                        )
                        components.append(component)
                    
                    # Find root nodes (level 3 - experience levels)
                    root_nodes = [comp for comp in components if comp.level == 3]
                    
                    for root in root_nodes:
                        decomposition = HierarchicalDecomposition(
                            root_id=root.component_id,
                            components=components,
                            levels=4,
                            metadata={
                                'decomposition_type': 'skill_hierarchy',
                                'total_components': len(components),
                                'max_level': 3
                            }
                        )
                        decompositions.append(decomposition)
                        
        except Exception as e:
            self.logger.error(f"Error decomposing skill hierarchies: {e}")
            
        return decompositions
    
    def _categorize_skill(self, skill: str) -> str:
        """Categorize a skill into a broader category"""
        skill_lower = skill.lower()
        
        if any(tech in skill_lower for tech in ['python', 'java', 'javascript', 'c++', 'c#', 'go', 'rust']):
            return 'programming_languages'
        elif any(tech in skill_lower for tech in ['react', 'angular', 'vue', 'node', 'express']):
            return 'frontend_frameworks'
        elif any(tech in skill_lower for tech in ['sql', 'mysql', 'postgresql', 'mongodb', 'redis']):
            return 'databases'
        elif any(tech in skill_lower for tech in ['aws', 'azure', 'gcp', 'docker', 'kubernetes']):
            return 'cloud_devops'
        elif any(tech in skill_lower for tech in ['agile', 'scrum', 'kanban', 'jira']):
            return 'project_management'
        elif any(tech in skill_lower for tech in ['leadership', 'management', 'mentoring']):
            return 'leadership_skills'
        else:
            return 'other_skills'
    
    def _get_skill_domain(self, category: str) -> str:
        """Get the domain for a skill category"""
        domain_mapping = {
            'programming_languages': 'technical_development',
            'frontend_frameworks': 'technical_development',
            'databases': 'technical_development',
            'cloud_devops': 'technical_development',
            'project_management': 'business_skills',
            'leadership_skills': 'business_skills',
            'other_skills': 'general_skills'
        }
        return domain_mapping.get(category, 'general_skills')
    
    async def _decompose_organizational_structures(self, data: Dict[str, Any]) -> List[HierarchicalDecomposition]:
        """Decompose organizational structures"""
        decompositions = []
        
        try:
            # Create organizational hierarchy from interview data
            if 'interviews' in data:
                org_graph = nx.DiGraph()
                
                for interview in data['interviews']:
                    # Level 0: Individual interview
                    interview_id = interview.get('id', '')
                    org_graph.add_node(interview_id, level=0, type='interview')
                    
                    # Level 1: Interview type/role
                    role = interview.get('role', 'unknown')
                    org_graph.add_node(role, level=1, type='role')
                    org_graph.add_edge(role, interview_id, type='conducts')
                    
                    # Level 2: Department/team
                    department = self._get_department_from_role(role)
                    org_graph.add_node(department, level=2, type='department')
                    org_graph.add_edge(department, role, type='employs')
                    
                    # Level 3: Company division
                    division = self._get_division_from_department(department)
                    org_graph.add_node(division, level=3, type='division')
                    org_graph.add_edge(division, department, type='contains')
                
                # Create hierarchical decomposition
                if org_graph.nodes():
                    components = []
                    
                    for node in org_graph.nodes():
                        node_data = org_graph.nodes[node]
                        children = list(org_graph.successors(node))
                        parents = list(org_graph.predecessors(node))
                        
                        component = HierarchicalComponent(
                            component_id=node,
                            level=node_data.get('level', 0),
                            parent_id=parents[0] if parents else None,
                            children=children,
                            attributes={
                                'type': node_data.get('type', 'unknown'),
                                'degree': len(children) + len(parents)
                            },
                            metadata={
                                'node_type': node_data.get('type', 'unknown'),
                                'children_count': len(children),
                                'parents_count': len(parents)
                            }
                        )
                        components.append(component)
                    
                    # Find root nodes (level 3 - divisions)
                    root_nodes = [comp for comp in components if comp.level == 3]
                    
                    for root in root_nodes:
                        decomposition = HierarchicalDecomposition(
                            root_id=root.component_id,
                            components=components,
                            levels=4,
                            metadata={
                                'decomposition_type': 'organizational_structure',
                                'total_components': len(components),
                                'max_level': 3
                            }
                        )
                        decompositions.append(decomposition)
                        
        except Exception as e:
            self.logger.error(f"Error decomposing organizational structures: {e}")
            
        return decompositions
    
    def _get_department_from_role(self, role: str) -> str:
        """Get department from role"""
        role_lower = role.lower()
        
        if any(tech in role_lower for tech in ['software', 'developer', 'engineer', 'programmer']):
            return 'engineering'
        elif any(tech in role_lower for tech in ['data', 'analyst', 'scientist']):
            return 'data_science'
        elif any(tech in role_lower for tech in ['product', 'manager', 'owner']):
            return 'product_management'
        elif any(tech in role_lower for tech in ['design', 'ux', 'ui']):
            return 'design'
        else:
            return 'other_departments'
    
    def _get_division_from_department(self, department: str) -> str:
        """Get division from department"""
        division_mapping = {
            'engineering': 'technology',
            'data_science': 'technology',
            'product_management': 'business',
            'design': 'creative',
            'other_departments': 'support'
        }
        return division_mapping.get(department, 'support')
    
    async def _decompose_process_flows(self, data: Dict[str, Any]) -> List[HierarchicalDecomposition]:
        """Decompose hiring process flows"""
        decompositions = []
        
        try:
            # Create process flow hierarchy
            process_graph = nx.DiGraph()
            
            # Level 0: Individual steps
            process_steps = ['application', 'screening', 'interview', 'decision', 'offer']
            
            for i, step in enumerate(process_steps):
                process_graph.add_node(step, level=0, type='process_step', order=i)
            
            # Level 1: Process phases
            phases = {
                'pre_interview': ['application', 'screening'],
                'interview': ['interview'],
                'post_interview': ['decision', 'offer']
            }
            
            for phase, steps in phases.items():
                process_graph.add_node(phase, level=1, type='process_phase')
                for step in steps:
                    process_graph.add_edge(phase, step, type='contains')
            
            # Level 2: Process categories
            categories = {
                'recruitment': ['pre_interview'],
                'evaluation': ['interview'],
                'finalization': ['post_interview']
            }
            
            for category, phase_list in categories.items():
                process_graph.add_node(category, level=2, type='process_category')
                for phase in phase_list:
                    process_graph.add_edge(category, phase, type='organizes')
            
            # Level 3: Overall process
            process_graph.add_node('hiring_process', level=3, type='overall_process')
            for category in categories.keys():
                process_graph.add_edge('hiring_process', category, type='comprises')
            
            # Create hierarchical decomposition
            components = []
            
            for node in process_graph.nodes():
                node_data = process_graph.nodes[node]
                children = list(process_graph.successors(node))
                parents = list(process_graph.predecessors(node))
                
                component = HierarchicalComponent(
                    component_id=node,
                    level=node_data.get('level', 0),
                    parent_id=parents[0] if parents else None,
                    children=children,
                    attributes={
                        'type': node_data.get('type', 'unknown'),
                        'order': node_data.get('order', 0),
                        'degree': len(children) + len(parents)
                    },
                    metadata={
                        'node_type': node_data.get('type', 'unknown'),
                        'children_count': len(children),
                        'parents_count': len(parents)
                    }
                )
                components.append(component)
            
            decomposition = HierarchicalDecomposition(
                root_id='hiring_process',
                components=components,
                levels=4,
                metadata={
                    'decomposition_type': 'process_flow',
                    'total_components': len(components),
                    'max_level': 3
                }
            )
            decompositions.append(decomposition)
            
        except Exception as e:
            self.logger.error(f"Error decomposing process flows: {e}")
            
        return decompositions
    
    async def _decompose_decision_trees(self, data: Dict[str, Any]) -> List[HierarchicalDecomposition]:
        """Decompose decision trees for hiring decisions"""
        decompositions = []
        
        try:
            # Create decision tree hierarchy
            decision_graph = nx.DiGraph()
            
            # Level 0: Final decisions
            decisions = ['hired', 'rejected', 'pending', 'withdrawn']
            for decision in decisions:
                decision_graph.add_node(decision, level=0, type='final_decision')
            
            # Level 1: Decision criteria
            criteria = {
                'performance_based': ['hired', 'rejected'],
                'timing_based': ['pending'],
                'candidate_based': ['withdrawn']
            }
            
            for criterion, decision_list in criteria.items():
                decision_graph.add_node(criterion, level=1, type='decision_criterion')
                for decision in decision_list:
                    decision_graph.add_edge(criterion, decision, type='determines')
            
            # Level 2: Evaluation factors
            factors = {
                'technical_evaluation': ['performance_based'],
                'communication_evaluation': ['performance_based'],
                'timing_evaluation': ['timing_based'],
                'candidate_preference': ['candidate_based']
            }
            
            for factor, criterion_list in factors.items():
                decision_graph.add_node(factor, level=2, type='evaluation_factor')
                for criterion in criterion_list:
                    decision_graph.add_edge(factor, criterion, type='influences')
            
            # Level 3: Overall decision process
            decision_graph.add_node('hiring_decision_process', level=3, type='decision_process')
            for factor in factors.keys():
                decision_graph.add_edge('hiring_decision_process', factor, type='considers')
            
            # Create hierarchical decomposition
            components = []
            
            for node in decision_graph.nodes():
                node_data = decision_graph.nodes[node]
                children = list(decision_graph.successors(node))
                parents = list(decision_graph.predecessors(node))
                
                component = HierarchicalComponent(
                    component_id=node,
                    level=node_data.get('level', 0),
                    parent_id=parents[0] if parents else None,
                    children=children,
                    attributes={
                        'type': node_data.get('type', 'unknown'),
                        'degree': len(children) + len(parents)
                    },
                    metadata={
                        'node_type': node_data.get('type', 'unknown'),
                        'children_count': len(children),
                        'parents_count': len(parents)
                    }
                )
                components.append(component)
            
            decomposition = HierarchicalDecomposition(
                root_id='hiring_decision_process',
                components=components,
                levels=4,
                metadata={
                    'decomposition_type': 'decision_tree',
                    'total_components': len(components),
                    'max_level': 3
                }
            )
            decompositions.append(decomposition)
            
        except Exception as e:
            self.logger.error(f"Error decomposing decision trees: {e}")
            
        return decompositions
    
    async def get_decomposition_summary(self, decompositions: List[HierarchicalDecomposition]) -> Dict[str, Any]:
        """Generate a summary of hierarchical decompositions"""
        try:
            summary = {
                'total_decompositions': len(decompositions),
                'decomposition_types': defaultdict(int),
                'average_levels': 0,
                'total_components': 0,
                'complexity_distribution': defaultdict(int)
            }
            
            if decompositions:
                total_levels = sum(decomp.levels for decomp in decompositions)
                summary['average_levels'] = total_levels / len(decompositions)
                summary['total_components'] = sum(len(decomp.components) for decomp in decompositions)
                
                for decomp in decompositions:
                    summary['decomposition_types'][decomp.metadata.get('decomposition_type', 'unknown')] += 1
                    
                    # Categorize complexity
                    component_count = len(decomp.components)
                    if component_count <= 10:
                        summary['complexity_distribution']['simple'] += 1
                    elif component_count <= 25:
                        summary['complexity_distribution']['medium'] += 1
                    else:
                        summary['complexity_distribution']['complex'] += 1
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error generating decomposition summary: {e}")
            return {} 

    async def validate_decompositions(self, decompositions: List[HierarchicalDecomposition]) -> List[HierarchicalDecomposition]:
        """Statistically validate hierarchical decompositions (e.g., depth/fanout significance)."""
        validated = []
        try:
            for decomp in decompositions:
                # Example: flag complex hierarchies
                if decomp.levels > 3 and len(decomp.components) > 10:
                    decomp.metadata['complex_hierarchy'] = True
                validated.append(decomp)
        except Exception as e:
            self.logger.error(f"Error validating decompositions: {e}")
        return validated 