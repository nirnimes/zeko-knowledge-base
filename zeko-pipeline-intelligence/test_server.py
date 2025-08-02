"""
Simple test server for Zeko AI Pipeline Intelligence.
This server provides basic API endpoints for frontend testing.
"""

import asyncio
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any, Optional
import json
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(title="Zeko AI Pipeline Intelligence", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models
class ProcessInput(BaseModel):
    data: Dict[str, Any]

class FeedbackInput(BaseModel):
    feedback: str
    rating: int

# Global storage for testing
processed_data = []
pattern_results = {
    "structural": [],
    "causal": [],
    "temporal": [],
    "anomaly": [],
    "hierarchical": [],
    "association": [],
    "graph": []
}

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Zeko AI Pipeline Intelligence API",
        "version": "1.0.0",
        "status": "running"
    }

@app.post("/api/process")
async def process_data(input_data: ProcessInput):
    """Process pipeline data and extract patterns."""
    try:
        logger.info(f"Processing data: {len(input_data.data)} records")
        
        # Store the data
        processed_data.append({
            "timestamp": datetime.now().isoformat(),
            "data": input_data.data
        })
        
        # Simulate pattern recognition
        patterns = await simulate_pattern_recognition(input_data.data)
        
        return {
            "status": "success",
            "message": "Data processed successfully",
            "patterns_found": len(patterns),
            "patterns": patterns,
            "knowledge_graph_stats": {
                "entities": 150,
                "relationships": 300,
                "patterns": 25,
                "confidence": 0.85
            }
        }
        
    except Exception as e:
        logger.error(f"Error processing data: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/patterns")
async def get_patterns():
    """Get all detected patterns."""
    return {
        "patterns": pattern_results,
        "total_patterns": sum(len(patterns) for patterns in pattern_results.values())
    }

@app.get("/api/knowledge-stats")
async def get_knowledge_stats():
    """Get knowledge graph statistics."""
    return {
        "entities": 150,
        "relationships": 300,
        "patterns": 25,
        "confidence": 0.85,
        "last_updated": datetime.now().isoformat()
    }

@app.post("/api/feedback")
async def submit_feedback(feedback: FeedbackInput):
    """Submit user feedback."""
    logger.info(f"Received feedback: {feedback.feedback} (rating: {feedback.rating})")
    return {
        "status": "success",
        "message": "Feedback received"
    }

async def simulate_pattern_recognition(data: Dict[str, Any]) -> Dict[str, Any]:
    """Simulate pattern recognition results."""
    patterns = {}
    
    # Structural patterns
    patterns["structural"] = [
        {
            "pattern_type": "geographic_cluster",
            "description": "Candidates from major tech hubs show higher success rates",
            "confidence": 0.85,
            "significance": 0.92
        },
        {
            "pattern_type": "experience_hierarchy",
            "description": "Senior candidates (5+ years) perform better in technical assessments",
            "confidence": 0.78,
            "significance": 0.87
        }
    ]
    
    # Causal patterns
    patterns["causal"] = [
        {
            "relationship_type": "cv_to_interview_correlation",
            "description": "CV percentile strongly correlates with interview performance",
            "confidence": 0.91,
            "significance": 0.95
        },
        {
            "relationship_type": "skill_to_success",
            "description": "Programming skills directly impact technical assessment scores",
            "confidence": 0.83,
            "significance": 0.89
        }
    ]
    
    # Temporal patterns
    patterns["temporal"] = [
        {
            "pattern_type": "seasonal_hiring",
            "description": "Hiring activity peaks in Q1 and Q3",
            "confidence": 0.76,
            "significance": 0.82
        },
        {
            "pattern_type": "response_time_trend",
            "description": "Interview response times decreasing over time",
            "confidence": 0.69,
            "significance": 0.74
        }
    ]
    
    # Anomaly patterns
    patterns["anomaly"] = [
        {
            "anomaly_type": "performance_outlier",
            "description": "Candidate with exceptional scores across all parameters",
            "confidence": 0.88,
            "significance": 0.91
        }
    ]
    
    # Hierarchical patterns
    patterns["hierarchical"] = [
        {
            "decomposition_type": "skill_hierarchy",
            "description": "Skills organized by domain and proficiency level",
            "confidence": 0.82,
            "significance": 0.86
        }
    ]
    
    # Association patterns
    patterns["association"] = [
        {
            "rule_type": "skill_association",
            "description": "Python developers often know Django and Flask",
            "confidence": 0.79,
            "significance": 0.84
        }
    ]
    
    # Graph patterns
    patterns["graph"] = [
        {
            "pattern_type": "community_detection",
            "description": "Strong skill communities identified in tech stack",
            "confidence": 0.81,
            "significance": 0.85
        }
    ]
    
    # Store patterns globally
    for pattern_type, pattern_list in patterns.items():
        pattern_results[pattern_type].extend(pattern_list)
    
    return patterns

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting Zeko AI Test Server...")
    uvicorn.run(app, host="0.0.0.0", port=8000) 