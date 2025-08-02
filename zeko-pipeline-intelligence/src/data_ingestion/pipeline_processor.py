"""
Pipeline data processor for Zeko AI Pipeline Intelligence.
Handles applicant and interview data processing with incremental updates.
"""

import json
from datetime import datetime
from typing import Dict, List, Any, Optional
import pandas as pd
from dataclasses import dataclass
import asyncio
import logging
from pathlib import Path

@dataclass
class ProcessingResult:
    """Result of data processing operation."""
    success: bool
    processed_count: int
    errors: List[str]
    timestamp: datetime
    episode_results: List[Any] = None

class ZekoPipelineProcessor:
    """
    Processes Zeko pipeline data incrementally and feeds it to the knowledge graph.
    Handles both applicant and interview data with proper validation and error handling.
    """
    
    def __init__(self, brain: 'ZekoBrainGraphiti'):
        """
        Initialize the pipeline processor.
        
        Args:
            brain: ZekoBrainGraphiti instance for knowledge graph operations
        """
        self.brain = brain
        self.logger = logging.getLogger(__name__)
        self.processed_applicants = set()
        self.processed_interviews = set()
        self.processing_stats = {
            "total_applicants_processed": 0,
            "total_interviews_processed": 0,
            "total_errors": 0,
            "last_processing_time": None
        }
    
    async def process_applicant_pipeline(self, data: Dict[str, Any]) -> ProcessingResult:
        """
        Process applicant pipeline data incrementally.
        
        Args:
            data: Dictionary containing applicant data
            
        Returns:
            ProcessingResult with processing statistics
        """
        errors = []
        processed_count = 0
        episode_results = []
        
        try:
            applicants = data.get("data", {}).get("applicants", [])
            
            if not applicants:
                self.logger.warning("No applicants found in data")
                return ProcessingResult(
                    success=True,
                    processed_count=0,
                    errors=["No applicants found in data"],
                    timestamp=datetime.now(),
                    episode_results=[]
                )
            
            self.logger.info(f"Processing {len(applicants)} applicants")
            
            for applicant in applicants:
                try:
                    candidate_id = applicant.get("candidateId")
                    if not candidate_id:
                        errors.append("Applicant missing candidateId")
                        continue
                    
                    if candidate_id not in self.processed_applicants:
                        # Process through knowledge graph
                        episode_result = await self.brain.process_applicant_data(applicant)
                        episode_results.append(episode_result)
                        
                        self.processed_applicants.add(candidate_id)
                        processed_count += 1
                        
                        # Extract patterns for this applicant
                        await self._extract_applicant_patterns(applicant)
                        
                        self.logger.debug(f"Processed applicant {applicant.get('name', 'Unknown')} (ID: {candidate_id})")
                    else:
                        self.logger.debug(f"Applicant {candidate_id} already processed")
                        
                except Exception as e:
                    error_msg = f"Error processing applicant {applicant.get('name', 'Unknown')}: {str(e)}"
                    errors.append(error_msg)
                    self.logger.error(error_msg)
            
            # Update processing stats
            self.processing_stats["total_applicants_processed"] += processed_count
            self.processing_stats["total_errors"] += len(errors)
            self.processing_stats["last_processing_time"] = datetime.now()
            
            return ProcessingResult(
                success=len(errors) == 0,
                processed_count=processed_count,
                errors=errors,
                timestamp=datetime.now(),
                episode_results=episode_results
            )
            
        except Exception as e:
            error_msg = f"Pipeline processing error: {str(e)}"
            self.logger.error(error_msg)
            return ProcessingResult(
                success=False,
                processed_count=processed_count,
                errors=[error_msg],
                timestamp=datetime.now(),
                episode_results=episode_results
            )
    
    async def process_interview_pipeline(self, data: Dict[str, Any]) -> ProcessingResult:
        """
        Process interview pipeline data incrementally.
        
        Args:
            data: Dictionary containing interview data
            
        Returns:
            ProcessingResult with processing statistics
        """
        errors = []
        processed_count = 0
        episode_results = []
        
        try:
            responses = data.get("data", {}).get("responses", [])
            
            if not responses:
                self.logger.warning("No interview responses found in data")
                return ProcessingResult(
                    success=True,
                    processed_count=0,
                    errors=["No interview responses found in data"],
                    timestamp=datetime.now(),
                    episode_results=[]
                )
            
            self.logger.info(f"Processing {len(responses)} interview responses")
            
            for response in responses:
                try:
                    response_id = response.get("responseId")
                    if not response_id:
                        errors.append("Interview response missing responseId")
                        continue
                    
                    if response_id not in self.processed_interviews:
                        # Process through knowledge graph
                        episode_result = await self.brain.process_interview_data(response)
                        episode_results.append(episode_result)
                        
                        self.processed_interviews.add(response_id)
                        processed_count += 1
                        
                        # Extract patterns for this interview
                        await self._extract_interview_patterns(response)
                        
                        self.logger.debug(f"Processed interview for {response.get('candidateName', 'Unknown')} (Response ID: {response_id})")
                    else:
                        self.logger.debug(f"Interview response {response_id} already processed")
                        
                except Exception as e:
                    error_msg = f"Error processing interview {response.get('candidateName', 'Unknown')}: {str(e)}"
                    errors.append(error_msg)
                    self.logger.error(error_msg)
            
            # Update processing stats
            self.processing_stats["total_interviews_processed"] += processed_count
            self.processing_stats["total_errors"] += len(errors)
            self.processing_stats["last_processing_time"] = datetime.now()
            
            return ProcessingResult(
                success=len(errors) == 0,
                processed_count=processed_count,
                errors=errors,
                timestamp=datetime.now(),
                episode_results=episode_results
            )
            
        except Exception as e:
            error_msg = f"Interview processing error: {str(e)}"
            self.logger.error(error_msg)
            return ProcessingResult(
                success=False,
                processed_count=processed_count,
                errors=[error_msg],
                timestamp=datetime.now(),
                episode_results=episode_results
            )
    
    async def _extract_applicant_patterns(self, applicant: Dict[str, Any]):
        """Extract patterns from applicant data for knowledge graph enrichment."""
        try:
            # Structural relationship patterns
            if applicant.get('currentLocation') and applicant.get('permanentLocation'):
                location_pattern = f"Location relationship: {applicant['currentLocation']} -> {applicant['permanentLocation']}"
                await self._add_pattern_episode(location_pattern, applicant['createdAt'])
            
            # Screening efficiency patterns
            screening_pattern = f"Screening efficiency: Must-have {applicant['mustHaveMatched']}/{applicant['mustHaveTotal']}, Could-have {applicant['couldHaveMatched']}/{applicant['couldHaveTotal']}"
            await self._add_pattern_episode(screening_pattern, applicant['createdAt'])
            
            # Timeline patterns
            created_date = datetime.fromisoformat(applicant["createdAt"].replace('Z', '+00:00'))
            if applicant.get('interviewStartDateTime'):
                interview_date = datetime.fromisoformat(applicant["interviewStartDateTime"].replace('Z', '+00:00'))
                days_to_interview = (interview_date - created_date).days
                timeline_pattern = f"Application timeline: {days_to_interview} days from application to interview"
                await self._add_pattern_episode(timeline_pattern, applicant['createdAt'])
            
            # Status transition patterns
            status_pattern = f"Status transition: {applicant['status']} with shortlisted={applicant['isShortlisted']}, scheduled={applicant['isScheduled']}"
            await self._add_pattern_episode(status_pattern, applicant['createdAt'])
            
        except Exception as e:
            self.logger.error(f"Error extracting applicant patterns: {e}")
    
    async def _extract_interview_patterns(self, interview: Dict[str, Any]):
        """Extract patterns from interview data for knowledge graph enrichment."""
        try:
            # Performance correlation patterns
            if 'score' in interview and 'communicationScore' in interview:
                if interview['communicationScore'] != 'Not assessed':
                    correlation_pattern = f"Score correlation: Overall {interview['score']} vs Communication {interview['communicationScore']}"
                    await self._add_pattern_episode(correlation_pattern, interview['interviewStartDateTime'])
            
            # Skill-performance patterns
            if 'cvSkills' in interview and 'score' in interview:
                skill_pattern = f"Skill-performance pattern: Skills '{interview['cvSkills'][:100]}...' -> Score {interview['score']}"
                await self._add_pattern_episode(skill_pattern, interview['interviewStartDateTime'])
            
            # Assessment consistency patterns
            assessment_scores = [interview.get(f'param{i}', 0) for i in range(1, 4) if interview.get(f'param{i}') != 'Not assessed']
            if assessment_scores and isinstance(assessment_scores[0], (int, float)):
                consistency_pattern = f"Assessment consistency: Scores {assessment_scores} for {interview['candidateName']}"
                await self._add_pattern_episode(consistency_pattern, interview['interviewStartDateTime'])
            
            # Interview timing patterns
            if 'timeTaken' in interview and 'questionAttempted' in interview:
                timing_pattern = f"Interview timing: {interview['timeTaken']} minutes for {interview['questionAttempted']} questions"
                await self._add_pattern_episode(timing_pattern, interview['interviewStartDateTime'])
            
            # Communication skill patterns
            if interview.get('communicationScore') and interview['communicationScore'] != 'Not assessed':
                comm_score = float(interview['communicationScore'])
                if comm_score >= 8:
                    comm_pattern = f"Excellent communication: {comm_score}/10 for {interview['candidateName']}"
                elif comm_score <= 4:
                    comm_pattern = f"Poor communication: {comm_score}/10 for {interview['candidateName']}"
                else:
                    comm_pattern = f"Average communication: {comm_score}/10 for {interview['candidateName']}"
                await self._add_pattern_episode(comm_pattern, interview['interviewStartDateTime'])
            
        except Exception as e:
            self.logger.error(f"Error extracting interview patterns: {e}")
    
    async def _add_pattern_episode(self, pattern: str, timestamp_str: str):
        """Add a pattern episode to the knowledge graph."""
        try:
            reference_time = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            episode_content = f"Pattern Discovery - {pattern}"
            await self.brain.brain.add_episode(episode_content, reference_time=reference_time)
        except Exception as e:
            self.logger.error(f"Error adding pattern episode: {e}")
    
    async def extract_applicant_entities(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract unique applicant entities from the data."""
        entities = []
        seen = set()
        try:
            applicants = data.get("data", {}).get("applicants", [])
            for applicant in applicants:
                candidate_id = applicant.get("candidateId")
                if not candidate_id or candidate_id in seen:
                    continue
                seen.add(candidate_id)
                entity = {
                    "type": "Applicant",
                    "candidateId": candidate_id,
                    "name": applicant.get("name"),
                    "email": applicant.get("email"),
                    "currentLocation": applicant.get("currentLocation"),
                    "permanentLocation": applicant.get("permanentLocation"),
                    "skills": applicant.get("cvSkills", []),
                    "status": applicant.get("status"),
                    "createdAt": applicant.get("createdAt"),
                }
                entities.append(entity)
            self.logger.info(f"Extracted {len(entities)} unique applicant entities.")
        except Exception as e:
            self.logger.error(f"Error extracting applicant entities: {e}")
        return entities

    async def extract_interview_entities(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract unique interview entities from the data."""
        entities = []
        seen = set()
        try:
            responses = data.get("data", {}).get("responses", [])
            for response in responses:
                response_id = response.get("responseId")
                if not response_id or response_id in seen:
                    continue
                seen.add(response_id)
                entity = {
                    "type": "Interview",
                    "responseId": response_id,
                    "candidateId": response.get("candidateId"),
                    "candidateName": response.get("candidateName"),
                    "interviewer": response.get("interviewerName"),
                    "score": response.get("score"),
                    "communicationScore": response.get("communicationScore"),
                    "interviewStartDateTime": response.get("interviewStartDateTime"),
                }
                entities.append(entity)
            self.logger.info(f"Extracted {len(entities)} unique interview entities.")
        except Exception as e:
            self.logger.error(f"Error extracting interview entities: {e}")
        return entities

    async def extract_applicant_relationships(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract relationships from applicant data (e.g., location, skills)."""
        relationships = []
        seen = set()
        try:
            applicants = data.get("data", {}).get("applicants", [])
            for applicant in applicants:
                candidate_id = applicant.get("candidateId")
                if not candidate_id or candidate_id in seen:
                    continue
                seen.add(candidate_id)
                # Candidate-Location
                if applicant.get("currentLocation"):
                    relationships.append({
                        "source": candidate_id,
                        "target": applicant["currentLocation"],
                        "type": "CURRENT_LOCATION"
                    })
                if applicant.get("permanentLocation"):
                    relationships.append({
                        "source": candidate_id,
                        "target": applicant["permanentLocation"],
                        "type": "PERMANENT_LOCATION"
                    })
                # Candidate-Skill
                for skill in applicant.get("cvSkills", []):
                    relationships.append({
                        "source": candidate_id,
                        "target": skill,
                        "type": "HAS_SKILL"
                    })
            self.logger.info(f"Extracted {len(relationships)} applicant relationships.")
        except Exception as e:
            self.logger.error(f"Error extracting applicant relationships: {e}")
        return relationships

    async def extract_interview_relationships(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract relationships from interview data (e.g., candidate-interviewer, candidate-score)."""
        relationships = []
        seen = set()
        try:
            responses = data.get("data", {}).get("responses", [])
            for response in responses:
                response_id = response.get("responseId")
                if not response_id or response_id in seen:
                    continue
                seen.add(response_id)
                candidate_id = response.get("candidateId")
                interviewer = response.get("interviewerName")
                if candidate_id and interviewer:
                    relationships.append({
                        "source": candidate_id,
                        "target": interviewer,
                        "type": "INTERVIEWED_BY"
                    })
                # Candidate-Score
                if candidate_id and response.get("score") is not None:
                    relationships.append({
                        "source": candidate_id,
                        "target": response["score"],
                        "type": "HAS_SCORE"
                    })
            self.logger.info(f"Extracted {len(relationships)} interview relationships.")
        except Exception as e:
            self.logger.error(f"Error extracting interview relationships: {e}")
        return relationships

    async def extract_applicant_temporal_patterns(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract temporal patterns from applicant data (e.g., application to interview timeline)."""
        patterns = []
        seen = set()
        try:
            applicants = data.get("data", {}).get("applicants", [])
            for applicant in applicants:
                candidate_id = applicant.get("candidateId")
                if not candidate_id or candidate_id in seen:
                    continue
                seen.add(candidate_id)
                created_at = applicant.get("createdAt")
                interview_at = applicant.get("interviewStartDateTime")
                if created_at and interview_at:
                    try:
                        created_dt = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                        interview_dt = datetime.fromisoformat(interview_at.replace('Z', '+00:00'))
                        days = (interview_dt - created_dt).days
                        patterns.append({
                            "candidateId": candidate_id,
                            "pattern": "APPLICATION_TO_INTERVIEW_TIMELINE",
                            "days": days,
                            "createdAt": created_at,
                            "interviewStartDateTime": interview_at
                        })
                    except Exception as e:
                        self.logger.warning(f"Error parsing dates for candidate {candidate_id}: {e}")
            self.logger.info(f"Extracted {len(patterns)} applicant temporal patterns.")
        except Exception as e:
            self.logger.error(f"Error extracting applicant temporal patterns: {e}")
        return patterns

    async def extract_interview_temporal_patterns(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract temporal patterns from interview data (e.g., interview scheduling trends)."""
        patterns = []
        seen = set()
        try:
            responses = data.get("data", {}).get("responses", [])
            for response in responses:
                response_id = response.get("responseId")
                if not response_id or response_id in seen:
                    continue
                seen.add(response_id)
                interview_at = response.get("interviewStartDateTime")
                if interview_at:
                    try:
                        interview_dt = datetime.fromisoformat(interview_at.replace('Z', '+00:00'))
                        weekday = interview_dt.strftime('%A')
                        patterns.append({
                            "responseId": response_id,
                            "pattern": "INTERVIEW_WEEKDAY",
                            "weekday": weekday,
                            "interviewStartDateTime": interview_at
                        })
                    except Exception as e:
                        self.logger.warning(f"Error parsing interview date for response {response_id}: {e}")
            self.logger.info(f"Extracted {len(patterns)} interview temporal patterns.")
        except Exception as e:
            self.logger.error(f"Error extracting interview temporal patterns: {e}")
        return patterns
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Returns:
            Dictionary containing processing statistics
        """
        return {
            **self.processing_stats,
            "processed_applicants_count": len(self.processed_applicants),
            "processed_interviews_count": len(self.processed_interviews),
            "total_episodes_processed": len(self.processed_applicants) + len(self.processed_interviews)
        }
    
    def reset_processing_state(self):
        """Reset the processing state (useful for testing or full reprocessing)."""
        self.processed_applicants.clear()
        self.processed_interviews.clear()
        self.processing_stats = {
            "total_applicants_processed": 0,
            "total_interviews_processed": 0,
            "total_errors": 0,
            "last_processing_time": None
        }
        self.logger.info("Processing state reset")
    
    def save_processing_state(self, filepath: str):
        """
        Save processing state to file.
        
        Args:
            filepath: Path to save the state file
        """
        try:
            state = {
                "processed_applicants": list(self.processed_applicants),
                "processed_interviews": list(self.processed_interviews),
                "processing_stats": self.processing_stats,
                "timestamp": datetime.now().isoformat()
            }
            
            with open(filepath, 'w') as f:
                json.dump(state, f, indent=2)
            
            self.logger.info(f"Processing state saved to {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error saving processing state: {e}")
    
    def load_processing_state(self, filepath: str):
        """
        Load processing state from file.
        
        Args:
            filepath: Path to the state file
        """
        try:
            with open(filepath, 'r') as f:
                state = json.load(f)
            
            self.processed_applicants = set(state.get("processed_applicants", []))
            self.processed_interviews = set(state.get("processed_interviews", []))
            self.processing_stats = state.get("processing_stats", self.processing_stats)
            
            self.logger.info(f"Processing state loaded from {filepath}")
            self.logger.info(f"Loaded {len(self.processed_applicants)} processed applicants and {len(self.processed_interviews)} processed interviews")
            
        except Exception as e:
            self.logger.error(f"Error loading processing state: {e}") 