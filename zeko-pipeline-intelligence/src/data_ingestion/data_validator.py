"""
Data validator for Zeko AI Pipeline Intelligence.
Validates applicant and interview data formats.
"""

from typing import Dict, List, Any, Optional
import logging
from datetime import datetime

class DataValidator:
    """Validates data formats and content for the pipeline."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def validate_applicant_data(self, data: Dict[str, Any]) -> List[str]:
        """Validate applicant data format and content."""
        errors = []
        
        # Check required fields
        required_fields = [
            "candidateId", "name", "email", "phone", "status",
            "isShortlisted", "isScheduled", "interviewAttempted",
            "mustHaveMatched", "mustHaveTotal", "couldHaveMatched",
            "couldHaveTotal", "redFlagsMatched", "redFlagsTotal",
            "createdAt"
        ]
        
        for field in required_fields:
            if field not in data:
                errors.append(f"Missing required field: {field}")
        
        # Validate data types
        if "candidateId" in data and not isinstance(data["candidateId"], str):
            errors.append("candidateId must be a string")
        
        if "score" in data and not isinstance(data["score"], (int, float)):
            errors.append("score must be a number")
        
        return errors
    
    def validate_interview_data(self, data: Dict[str, Any]) -> List[str]:
        """Validate interview data format and content."""
        errors = []
        
        # Check required fields
        required_fields = [
            "responseId", "candidateId", "candidateName", "score",
            "status", "interviewStartDateTime"
        ]
        
        for field in required_fields:
            if field not in data:
                errors.append(f"Missing required field: {field}")
        
        # Validate data types
        if "responseId" in data and not isinstance(data["responseId"], str):
            errors.append("responseId must be a string")
        
        if "score" in data and not isinstance(data["score"], (int, float)):
            errors.append("score must be a number")
        
        return errors 