"""
Entity Extractor for Zeko AI Knowledge Graph.

This module handles entity extraction from JSON pipeline data,
including applicant and interview entities with proper validation.
"""

import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Entity:
    """Represents an extracted entity."""
    entity_id: str
    entity_type: str
    properties: Dict[str, Any]
    confidence: float
    source: str
    timestamp: datetime


class EntityExtractor:
    """Extracts entities from JSON pipeline data."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    async def extract_applicant_entities(self, applicant_data: Dict[str, Any]) -> List[Entity]:
        """Extract entities from applicant data."""
        entities = []
        try:
            # Extract candidate entity
            if 'candidateId' in applicant_data:
                entities.append(Entity(
                    entity_id=f"candidate_{applicant_data['candidateId']}",
                    entity_type="Candidate",
                    properties={
                        'candidateId': applicant_data['candidateId'],
                        'name': applicant_data.get('name', ''),
                        'email': applicant_data.get('email', ''),
                        'phone': applicant_data.get('phone', ''),
                        'currentLocation': applicant_data.get('currentLocation', ''),
                        'permanentLocation': applicant_data.get('permanentLocation', ''),
                        'experience': applicant_data.get('experience', 0),
                        'cvPercentile': applicant_data.get('cvPercentile', 0)
                    },
                    confidence=0.9,
                    source="applicant_data",
                    timestamp=datetime.now()
                ))
            
            # Extract location entities
            if 'currentLocation' in applicant_data:
                entities.append(Entity(
                    entity_id=f"location_{applicant_data['currentLocation']}",
                    entity_type="Location",
                    properties={
                        'name': applicant_data['currentLocation'],
                        'type': 'current'
                    },
                    confidence=0.8,
                    source="applicant_data",
                    timestamp=datetime.now()
                ))
                
            if 'permanentLocation' in applicant_data:
                entities.append(Entity(
                    entity_id=f"location_{applicant_data['permanentLocation']}",
                    entity_type="Location",
                    properties={
                        'name': applicant_data['permanentLocation'],
                        'type': 'permanent'
                    },
                    confidence=0.8,
                    source="applicant_data",
                    timestamp=datetime.now()
                ))
                
        except Exception as e:
            self.logger.error(f"Error extracting applicant entities: {e}")
            
        return entities
        
    async def extract_interview_entities(self, interview_data: Dict[str, Any]) -> List[Entity]:
        """Extract entities from interview data."""
        entities = []
        try:
            # Extract interview entity
            if 'responseId' in interview_data:
                entities.append(Entity(
                    entity_id=f"interview_{interview_data['responseId']}",
                    entity_type="Interview",
                    properties={
                        'responseId': interview_data['responseId'],
                        'candidateId': interview_data.get('candidateId', ''),
                        'interviewStartDateTime': interview_data.get('interviewStartDateTime', ''),
                        'timeTaken': interview_data.get('timeTaken', 0),
                        'overallScore': interview_data.get('overallScore', 0)
                    },
                    confidence=0.9,
                    source="interview_data",
                    timestamp=datetime.now()
                ))
                
            # Extract assessment entities
            for i in range(1, 11):
                param_key = f'param{i}'
                if param_key in interview_data:
                    entities.append(Entity(
                        entity_id=f"assessment_{interview_data['responseId']}_{param_key}",
                        entity_type="Assessment",
                        properties={
                            'parameter': param_key,
                            'score': interview_data[param_key],
                            'interviewId': interview_data.get('responseId', '')
                        },
                        confidence=0.8,
                        source="interview_data",
                        timestamp=datetime.now()
                    ))
                    
        except Exception as e:
            self.logger.error(f"Error extracting interview entities: {e}")
            
        return entities
        
    async def extract_skill_entities(self, cv_skills: str) -> List[Entity]:
        """Extract skill entities from CV skills string."""
        entities = []
        try:
            if cv_skills:
                skills = [skill.strip() for skill in cv_skills.split(',') if skill.strip()]
                for skill in skills:
                    entities.append(Entity(
                        entity_id=f"skill_{skill.lower().replace(' ', '_')}",
                        entity_type="Skill",
                        properties={
                            'name': skill,
                            'category': self._categorize_skill(skill)
                        },
                        confidence=0.7,
                        source="cv_skills",
                        timestamp=datetime.now()
                    ))
        except Exception as e:
            self.logger.error(f"Error extracting skill entities: {e}")
            
        return entities
        
    def _categorize_skill(self, skill: str) -> str:
        """Categorize a skill into a domain."""
        skill_lower = skill.lower()
        
        if any(tech in skill_lower for tech in ['python', 'java', 'javascript', 'react', 'node']):
            return "Programming"
        elif any(tech in skill_lower for tech in ['sql', 'database', 'mongodb', 'mysql']):
            return "Database"
        elif any(tech in skill_lower for tech in ['aws', 'cloud', 'azure', 'docker']):
            return "DevOps"
        elif any(tech in skill_lower for tech in ['management', 'leadership', 'team']):
            return "Management"
        else:
            return "Other" 