"""
Relationship Mapper for Zeko AI Knowledge Graph.

This module handles relationship mapping between entities,
including temporal and bi-temporal relationships.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Relationship:
    """Represents a relationship between entities."""
    relationship_id: str
    source_entity_id: str
    target_entity_id: str
    relationship_type: str
    properties: Dict[str, Any]
    confidence: float
    source: str
    timestamp: datetime
    valid_from: datetime
    valid_to: Optional[datetime] = None


class RelationshipMapper:
    """Maps relationships between entities in the knowledge graph."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    async def map_applicant_relationships(self, applicant_data: Dict[str, Any]) -> List[Relationship]:
        """Map relationships from applicant data."""
        relationships = []
        try:
            candidate_id = applicant_data.get('candidateId')
            if not candidate_id:
                return relationships
                
            # Map candidate to locations
            if 'currentLocation' in applicant_data:
                relationships.append(Relationship(
                    relationship_id=f"lives_in_{candidate_id}_{applicant_data['currentLocation']}",
                    source_entity_id=f"candidate_{candidate_id}",
                    target_entity_id=f"location_{applicant_data['currentLocation']}",
                    relationship_type="LIVES_IN",
                    properties={
                        'location_type': 'current',
                        'confidence': 0.9
                    },
                    confidence=0.9,
                    source="applicant_data",
                    timestamp=datetime.now(),
                    valid_from=datetime.now()
                ))
                
            if 'permanentLocation' in applicant_data:
                relationships.append(Relationship(
                    relationship_id=f"permanent_residence_{candidate_id}_{applicant_data['permanentLocation']}",
                    source_entity_id=f"candidate_{candidate_id}",
                    target_entity_id=f"location_{applicant_data['permanentLocation']}",
                    relationship_type="PERMANENT_RESIDENCE",
                    properties={
                        'location_type': 'permanent',
                        'confidence': 0.9
                    },
                    confidence=0.9,
                    source="applicant_data",
                    timestamp=datetime.now(),
                    valid_from=datetime.now()
                ))
                
            # Map candidate to skills
            if 'cvSkills' in applicant_data:
                skills = [skill.strip() for skill in applicant_data['cvSkills'].split(',') if skill.strip()]
                for skill in skills:
                    skill_id = f"skill_{skill.lower().replace(' ', '_')}"
                    relationships.append(Relationship(
                        relationship_id=f"has_skill_{candidate_id}_{skill_id}",
                        source_entity_id=f"candidate_{candidate_id}",
                        target_entity_id=skill_id,
                        relationship_type="HAS_SKILL",
                        properties={
                            'skill_name': skill,
                            'confidence': 0.8
                        },
                        confidence=0.8,
                        source="applicant_data",
                        timestamp=datetime.now(),
                        valid_from=datetime.now()
                    ))
                    
        except Exception as e:
            self.logger.error(f"Error mapping applicant relationships: {e}")
            
        return relationships
        
    async def map_interview_relationships(self, interview_data: Dict[str, Any]) -> List[Relationship]:
        """Map relationships from interview data."""
        relationships = []
        try:
            response_id = interview_data.get('responseId')
            candidate_id = interview_data.get('candidateId')
            
            if not response_id or not candidate_id:
                return relationships
                
            # Map candidate to interview
            relationships.append(Relationship(
                relationship_id=f"participated_in_{candidate_id}_{response_id}",
                source_entity_id=f"candidate_{candidate_id}",
                target_entity_id=f"interview_{response_id}",
                relationship_type="PARTICIPATED_IN",
                properties={
                    'interview_date': interview_data.get('interviewStartDateTime', ''),
                    'time_taken': interview_data.get('timeTaken', 0),
                    'overall_score': interview_data.get('overallScore', 0)
                },
                confidence=0.9,
                source="interview_data",
                timestamp=datetime.now(),
                valid_from=datetime.now()
            ))
            
            # Map interview to assessments
            for i in range(1, 11):
                param_key = f'param{i}'
                if param_key in interview_data:
                    relationships.append(Relationship(
                        relationship_id=f"includes_assessment_{response_id}_{param_key}",
                        source_entity_id=f"interview_{response_id}",
                        target_entity_id=f"assessment_{response_id}_{param_key}",
                        relationship_type="INCLUDES_ASSESSMENT",
                        properties={
                            'parameter': param_key,
                            'score': interview_data[param_key]
                        },
                        confidence=0.8,
                        source="interview_data",
                        timestamp=datetime.now(),
                        valid_from=datetime.now()
                    ))
                    
        except Exception as e:
            self.logger.error(f"Error mapping interview relationships: {e}")
            
        return relationships
        
    async def map_temporal_relationships(self, data: Dict[str, Any]) -> List[Relationship]:
        """Map temporal relationships based on timestamps."""
        relationships = []
        try:
            # Extract temporal patterns
            if 'createdAt' in data:
                created_time = datetime.fromisoformat(data['createdAt'].replace('Z', '+00:00'))
                
                # Map to time periods
                hour = created_time.hour
                if 9 <= hour <= 17:
                    period = "business_hours"
                elif 18 <= hour <= 22:
                    period = "evening"
                else:
                    period = "off_hours"
                    
                relationships.append(Relationship(
                    relationship_id=f"created_during_{data.get('candidateId', 'unknown')}_{period}",
                    source_entity_id=f"candidate_{data.get('candidateId', 'unknown')}",
                    target_entity_id=f"time_period_{period}",
                    relationship_type="CREATED_DURING",
                    properties={
                        'hour': hour,
                        'period': period,
                        'confidence': 0.7
                    },
                    confidence=0.7,
                    source="temporal_analysis",
                    timestamp=datetime.now(),
                    valid_from=created_time
                ))
                
        except Exception as e:
            self.logger.error(f"Error mapping temporal relationships: {e}")
            
        return relationships
        
    async def map_causal_relationships(self, applicant_data: Dict[str, Any], interview_data: Dict[str, Any]) -> List[Relationship]:
        """Map causal relationships between applicant and interview data."""
        relationships = []
        try:
            candidate_id = applicant_data.get('candidateId')
            response_id = interview_data.get('responseId')
            
            if not candidate_id or not response_id:
                return relationships
                
            # Map CV percentile to interview performance
            cv_percentile = applicant_data.get('cvPercentile', 0)
            overall_score = interview_data.get('overallScore', 0)
            
            if cv_percentile > 0 and overall_score > 0:
                # Determine relationship strength
                if cv_percentile > 80 and overall_score > 8:
                    relationship_type = "STRONG_POSITIVE_CORRELATION"
                    confidence = 0.9
                elif cv_percentile < 50 and overall_score < 5:
                    relationship_type = "STRONG_NEGATIVE_CORRELATION"
                    confidence = 0.8
                else:
                    relationship_type = "WEAK_CORRELATION"
                    confidence = 0.6
                    
                relationships.append(Relationship(
                    relationship_id=f"cv_to_interview_{candidate_id}_{response_id}",
                    source_entity_id=f"candidate_{candidate_id}",
                    target_entity_id=f"interview_{response_id}",
                    relationship_type=relationship_type,
                    properties={
                        'cv_percentile': cv_percentile,
                        'overall_score': overall_score,
                        'correlation_type': relationship_type
                    },
                    confidence=confidence,
                    source="causal_analysis",
                    timestamp=datetime.now(),
                    valid_from=datetime.now()
                ))
                
        except Exception as e:
            self.logger.error(f"Error mapping causal relationships: {e}")
            
        return relationships 