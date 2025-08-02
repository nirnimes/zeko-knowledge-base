"""
Central knowledge graph brain for Zeko AI pipeline intelligence.
Handles all knowledge graph operations, entity extraction, and relationship mapping.
"""

from graphiti_core import Graphiti
from graphiti_core.llm_client.openai_client import OpenAIClient, LLMConfig
from graphiti_core.embedder.openai import OpenAIEmbedder, OpenAIEmbedderConfig
from graphiti_core.cross_encoder.openai_reranker_client import OpenAIRerankerClient
from datetime import datetime
from typing import Dict, List, Optional, Any
import json
import logging
import asyncio
from dataclasses import dataclass

@dataclass
class EpisodeResult:
    """Result of episode processing in the knowledge graph."""
    episode_id: str
    content: str
    reference_time: datetime
    entities_extracted: int
    relationships_created: int
    patterns_discovered: List[str]

class ZekoBrainGraphiti:
    """
    Central knowledge graph brain for Zeko AI pipeline intelligence.
    Handles all knowledge graph operations, entity extraction, and relationship mapping.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Zeko brain with Graphiti integration.
        
        Args:
            config: Configuration dictionary containing database and OpenAI settings
        """
        self.config = config
        self.brain = self._initialize_graphiti()
        self.logger = logging.getLogger(__name__)
        self.processed_episodes = set()
        
    def _initialize_graphiti(self) -> Graphiti:
        """Initialize Graphiti with proper configuration."""
        try:
            llm_config = LLMConfig(
                api_key=self.config["OPENAI_API_KEY"],
                model=self.config.get("LLM_MODEL", "gpt-4o-mini"),
                small_model=self.config.get("SMALL_MODEL", "gpt-4o-mini")
            )
            
            llm_client = OpenAIClient(config=llm_config)
            
            embedder = OpenAIEmbedder(
                config=OpenAIEmbedderConfig(
                    api_key=self.config["OPENAI_API_KEY"],
                    embedding_model=self.config.get("EMBEDDING_MODEL", "text-embedding-3-small")
                )
            )
            
            cross_encoder = OpenAIRerankerClient(
                llm_config=LLMConfig(model=llm_config.small_model),
                client=llm_client
            )
            
            brain = Graphiti(
                self.config["DATABASE_URL"],
                self.config["DATABASE_USERNAME"],
                self.config["DATABASE_PASSWORD"],
                llm_client=llm_client,
                embedder=embedder,
                cross_encoder=cross_encoder
            )
            
            self.logger.info("Graphiti brain initialized successfully")
            return brain
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Graphiti brain: {e}")
            raise
    
    async def process_applicant_data(self, applicant: Dict[str, Any]) -> EpisodeResult:
        """
        Process applicant data and create knowledge graph episode.
        
        Args:
            applicant: Applicant data dictionary
            
        Returns:
            EpisodeResult containing processing results
        """
        episode_content = self._create_applicant_episode(applicant)
        reference_time = datetime.fromisoformat(applicant["createdAt"].replace('Z', '+00:00'))
        
        # Check if already processed
        episode_hash = f"applicant_{applicant['candidateId']}_{reference_time.isoformat()}"
        if episode_hash in self.processed_episodes:
            self.logger.info(f"Applicant {applicant['name']} already processed")
            return EpisodeResult(
                episode_id="",
                content=episode_content,
                reference_time=reference_time,
                entities_extracted=0,
                relationships_created=0,
                patterns_discovered=[]
            )
        
        try:
            episode_id = await self.brain.add_episode(
                episode_content, 
                reference_time=reference_time
            )
            
            # Extract entities and relationships
            entities = self._extract_applicant_entities(applicant)
            relationships = self._create_applicant_relationships(applicant)
            patterns = self._discover_applicant_patterns(applicant)
            
            self.processed_episodes.add(episode_hash)
            
            self.logger.info(f"Processed applicant {applicant['name']} - Episode ID: {episode_id}")
            
            return EpisodeResult(
                episode_id=episode_id,
                content=episode_content,
                reference_time=reference_time,
                entities_extracted=len(entities),
                relationships_created=len(relationships),
                patterns_discovered=patterns
            )
            
        except Exception as e:
            self.logger.error(f"Error processing applicant {applicant['name']}: {e}")
            raise
    
    async def process_interview_data(self, interview: Dict[str, Any]) -> EpisodeResult:
        """
        Process interview data and create knowledge graph episode.
        
        Args:
            interview: Interview data dictionary
            
        Returns:
            EpisodeResult containing processing results
        """
        episode_content = self._create_interview_episode(interview)
        reference_time = datetime.fromisoformat(interview["interviewStartDateTime"].replace('Z', '+00:00'))
        
        # Check if already processed
        episode_hash = f"interview_{interview['responseId']}_{reference_time.isoformat()}"
        if episode_hash in self.processed_episodes:
            self.logger.info(f"Interview {interview['candidateName']} already processed")
            return EpisodeResult(
                episode_id="",
                content=episode_content,
                reference_time=reference_time,
                entities_extracted=0,
                relationships_created=0,
                patterns_discovered=[]
            )
        
        try:
            episode_id = await self.brain.add_episode(
                episode_content,
                reference_time=reference_time
            )
            
            # Extract entities and relationships
            entities = self._extract_interview_entities(interview)
            relationships = self._create_interview_relationships(interview)
            patterns = self._discover_interview_patterns(interview)
            
            self.processed_episodes.add(episode_hash)
            
            self.logger.info(f"Processed interview for {interview['candidateName']} - Episode ID: {episode_id}")
            
            return EpisodeResult(
                episode_id=episode_id,
                content=episode_content,
                reference_time=reference_time,
                entities_extracted=len(entities),
                relationships_created=len(relationships),
                patterns_discovered=patterns
            )
            
        except Exception as e:
            self.logger.error(f"Error processing interview {interview['candidateName']}: {e}")
            raise
    
    def _create_applicant_episode(self, applicant: Dict[str, Any]) -> str:
        """Create structured episode content for applicant data."""
        return f"""
        Candidate Profile Analysis:
        
        Identity: {applicant['name']} (ID: {applicant['candidateId']})
        Contact: {applicant['email']}, {applicant['phone']}
        
        Pipeline Status:
        - Current Status: {applicant['status']}
        - Shortlisted: {applicant['isShortlisted']}
        - Interview Scheduled: {applicant['isScheduled']}
        - Interview Attempted: {applicant['interviewAttempted']}
        
        Screening Results:
        - Must-Have Requirements: {applicant['mustHaveMatched']}/{applicant['mustHaveTotal']}
        - Could-Have Requirements: {applicant['couldHaveMatched']}/{applicant['couldHaveTotal']}
        - Red Flags: {applicant['redFlagsMatched']}/{applicant['redFlagsTotal']}
        
        Candidate Expectations:
        - Expected CTC: {applicant.get('expectedCTC', 'Not specified')}
        - Earliest Start Date: {applicant.get('earliestStartDate', 'Not specified')}
        - Current Location: {applicant.get('currentLocation', 'Not specified')}
        - Permanent Location: {applicant.get('permanentLocation', 'Not specified')}
        
        Timeline:
        - Application Created: {applicant['createdAt']}
        - Interview Window: {applicant.get('interviewStartDateTime', 'Not scheduled')} to {applicant.get('interviewEndDateTime', 'Not scheduled')}
        """
    
    def _create_interview_episode(self, interview: Dict[str, Any]) -> str:
        """Create structured episode content for interview data."""
        return f"""
        Interview Assessment Results:
        
        Candidate: {interview['candidateName']} (ID: {interview['candidateId']})
        Interview Response ID: {interview['responseId']}
        
        Overall Performance:
        - Total Score: {interview['score']}/100
        - Questions Attempted: {interview.get('questionAttempted', 0)}
        - Time Taken: {interview.get('timeTaken', 0)} minutes
        - Interview Status: {interview['status']}
        
        Assessment Scores:
        - Motivation and Drive: {interview.get('param1', 'Not assessed')}
        - Cold Call Pitching: {interview.get('param2', 'Not assessed')}
        - Customer Needs Analysis: {interview.get('param3', 'Not assessed')}
        
        Communication Analysis:
        - Pronunciation Score: {interview.get('pronunciation', 'Not assessed')}
        - Fluency Score: {interview.get('fluency', 'Not assessed')}
        - Overall Communication Score: {interview.get('communicationScore', 'Not assessed')}
        
        Resume Analysis:
        - CV Percentile: {interview.get('cvPercentile', 'Not analyzed')}
        - CV Skills: {interview.get('cvSkills', 'Not extracted')}
        - HR Screening Match: {interview.get('hrScreeningMatchPercentage', 'Not calculated')}%
        - HR Screening Fit: {interview.get('hrScreeningFit', 'Not determined')}
        
        Additional Insights:
        - SaaS Knowledge: {interview.get('param4', 'Not assessed')}
        - Sales Experience: {interview.get('param5', 'Not assessed')}
        - Pressure Handling: {interview.get('param6', 'Not assessed')}
        - Joining Intent: {interview.get('param8', 'Not assessed')}
        - Relocation Readiness: {interview.get('param10', 'Not assessed')}
        
        Interview Metadata:
        - Attempt Type: {interview.get('attemptType', 'Unknown')}
        - Attempt Count: {interview.get('attemptCount', 0)}
        - Screen Leave Count: {interview.get('screenLeaveCount', 0)}
        - Cheating Probability: {interview.get('cheatingProbability', 'Not detected')}
        """
    
    def _extract_applicant_entities(self, applicant: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract entities from applicant data."""
        entities = []
        
        # Core entities
        entities.append({
            "type": "candidate",
            "id": applicant['candidateId'],
            "name": applicant['name'],
            "email": applicant['email'],
            "phone": applicant['phone']
        })
        
        # Location entities
        if applicant.get('currentLocation'):
            entities.append({
                "type": "location",
                "id": f"current_{applicant['candidateId']}",
                "name": applicant['currentLocation'],
                "location_type": "current"
            })
        
        if applicant.get('permanentLocation'):
            entities.append({
                "type": "location", 
                "id": f"permanent_{applicant['candidateId']}",
                "name": applicant['permanentLocation'],
                "location_type": "permanent"
            })
        
        # Screening entities
        entities.append({
            "type": "screening_result",
            "id": f"screening_{applicant['candidateId']}",
            "must_have_matched": applicant['mustHaveMatched'],
            "must_have_total": applicant['mustHaveTotal'],
            "could_have_matched": applicant['couldHaveMatched'],
            "could_have_total": applicant['couldHaveTotal'],
            "red_flags_matched": applicant['redFlagsMatched'],
            "red_flags_total": applicant['redFlagsTotal']
        })
        
        return entities
    
    def _extract_interview_entities(self, interview: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract entities from interview data."""
        entities = []
        
        # Core entities
        entities.append({
            "type": "interview_response",
            "id": interview['responseId'],
            "candidate_id": interview['candidateId'],
            "candidate_name": interview['candidateName'],
            "score": interview['score'],
            "status": interview['status']
        })
        
        # Assessment entities
        assessment_params = ['param1', 'param2', 'param3', 'param4', 'param5', 'param6', 'param8', 'param10']
        for param in assessment_params:
            if interview.get(param) and interview[param] != 'Not assessed':
                entities.append({
                    "type": "assessment_score",
                    "id": f"{param}_{interview['responseId']}",
                    "parameter": param,
                    "score": interview[param],
                    "response_id": interview['responseId']
                })
        
        # Communication entities
        if interview.get('communicationScore') and interview['communicationScore'] != 'Not assessed':
            entities.append({
                "type": "communication_score",
                "id": f"comm_{interview['responseId']}",
                "pronunciation": interview.get('pronunciation'),
                "fluency": interview.get('fluency'),
                "overall_score": interview['communicationScore']
            })
        
        return entities
    
    def _create_applicant_relationships(self, applicant: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create relationships for applicant data."""
        relationships = []
        
        # Location relationships
        if applicant.get('currentLocation') and applicant.get('permanentLocation'):
            relationships.append({
                "source": f"current_{applicant['candidateId']}",
                "target": f"permanent_{applicant['candidateId']}",
                "type": "location_migration",
                "candidate_id": applicant['candidateId']
            })
        
        # Screening relationships
        relationships.append({
            "source": applicant['candidateId'],
            "target": f"screening_{applicant['candidateId']}",
            "type": "has_screening_result",
            "candidate_id": applicant['candidateId']
        })
        
        return relationships
    
    def _create_interview_relationships(self, interview: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create relationships for interview data."""
        relationships = []
        
        # Candidate-interview relationship
        relationships.append({
            "source": interview['candidateId'],
            "target": interview['responseId'],
            "type": "participated_in_interview",
            "candidate_id": interview['candidateId'],
            "response_id": interview['responseId']
        })
        
        # Assessment relationships
        assessment_params = ['param1', 'param2', 'param3', 'param4', 'param5', 'param6', 'param8', 'param10']
        for param in assessment_params:
            if interview.get(param) and interview[param] != 'Not assessed':
                relationships.append({
                    "source": interview['responseId'],
                    "target": f"{param}_{interview['responseId']}",
                    "type": "has_assessment_score",
                    "parameter": param,
                    "score": interview[param]
                })
        
        return relationships
    
    def _discover_applicant_patterns(self, applicant: Dict[str, Any]) -> List[str]:
        """Discover patterns in applicant data."""
        patterns = []
        
        # Screening efficiency pattern
        must_have_ratio = applicant['mustHaveMatched'] / max(applicant['mustHaveTotal'], 1)
        if must_have_ratio >= 0.8:
            patterns.append("High must-have requirement match")
        elif must_have_ratio <= 0.3:
            patterns.append("Low must-have requirement match")
        
        # Location pattern
        if applicant.get('currentLocation') and applicant.get('permanentLocation'):
            if applicant['currentLocation'] != applicant['permanentLocation']:
                patterns.append("Candidate willing to relocate")
        
        # Timeline pattern
        created_date = datetime.fromisoformat(applicant["createdAt"].replace('Z', '+00:00'))
        if applicant.get('interviewStartDateTime'):
            interview_date = datetime.fromisoformat(applicant["interviewStartDateTime"].replace('Z', '+00:00'))
            days_to_interview = (interview_date - created_date).days
            if days_to_interview <= 3:
                patterns.append("Fast interview scheduling")
            elif days_to_interview >= 14:
                patterns.append("Slow interview scheduling")
        
        return patterns
    
    def _discover_interview_patterns(self, interview: Dict[str, Any]) -> List[str]:
        """Discover patterns in interview data."""
        patterns = []
        
        # Performance patterns
        if interview['score'] >= 80:
            patterns.append("High performing candidate")
        elif interview['score'] <= 40:
            patterns.append("Low performing candidate")
        
        # Communication patterns
        if interview.get('communicationScore') and interview['communicationScore'] != 'Not assessed':
            comm_score = float(interview['communicationScore'])
            if comm_score >= 8:
                patterns.append("Excellent communication skills")
            elif comm_score <= 4:
                patterns.append("Poor communication skills")
        
        # Assessment consistency patterns
        assessment_scores = [interview.get(f'param{i}', 0) for i in range(1, 7) if interview.get(f'param{i}') != 'Not assessed']
        if assessment_scores and isinstance(assessment_scores[0], (int, float)):
            score_variance = max(assessment_scores) - min(assessment_scores)
            if score_variance <= 2:
                patterns.append("Consistent assessment scores")
            elif score_variance >= 5:
                patterns.append("Inconsistent assessment scores")
        
        # Time patterns
        if interview.get('timeTaken') and interview.get('questionAttempted'):
            avg_time_per_question = interview['timeTaken'] / max(interview['questionAttempted'], 1)
            if avg_time_per_question <= 2:
                patterns.append("Fast response time")
            elif avg_time_per_question >= 5:
                patterns.append("Slow response time")
        
        return patterns
    
    async def query_insights(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Query the knowledge graph for insights.
        
        Args:
            query: Natural language query
            max_results: Maximum number of results to return
            
        Returns:
            List of insight dictionaries with content and relevance scores
        """
        try:
            results = await self.brain.search(query, max_results=max_results)
            return [{"content": result.fact, "relevance": result.score} for result in results]
        except Exception as e:
            self.logger.error(f"Error querying insights: {e}")
            return []
    
    async def get_pipeline_analytics(self) -> Dict[str, Any]:
        """
        Get comprehensive pipeline analytics from knowledge graph.
        
        Returns:
            Dictionary containing analytics results
        """
        queries = [
            "What are the common patterns in successful candidate interviews?",
            "Which screening criteria correlate with interview success?",
            "What are the main bottlenecks in the hiring pipeline?",
            "Which communication skills predict hiring success?",
            "What geographical patterns exist in candidate applications?"
        ]
        
        analytics = {}
        for query in queries:
            try:
                results = await self.query_insights(query, max_results=3)
                analytics[query] = results
            except Exception as e:
                self.logger.error(f"Error getting analytics for query '{query}': {e}")
                analytics[query] = []
            
        return analytics
    
    async def get_pattern_summary(self) -> Dict[str, Any]:
        """
        Get a summary of discovered patterns.
        
        Returns:
            Dictionary containing pattern summary
        """
        try:
            # Query for different types of patterns
            pattern_queries = [
                "structural patterns in hiring pipeline",
                "causal relationships in candidate success",
                "temporal trends in interview performance",
                "anomalies in candidate behavior",
                "hierarchical patterns in requirements",
                "association patterns in successful hires",
                "graph relationships between entities"
            ]
            
            pattern_summary = {}
            for query in pattern_queries:
                results = await self.query_insights(query, max_results=2)
                pattern_summary[query] = results
            
            return pattern_summary
            
        except Exception as e:
            self.logger.error(f"Error getting pattern summary: {e}")
            return {}
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """
        Get processing statistics.
        
        Returns:
            Dictionary containing processing statistics
        """
        return {
            "processed_episodes": len(self.processed_episodes),
            "brain_initialized": self.brain is not None,
            "config_valid": all(key in self.config for key in ["OPENAI_API_KEY", "DATABASE_URL"])
        } 