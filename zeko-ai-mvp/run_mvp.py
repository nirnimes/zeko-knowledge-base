#!/usr/bin/env python3
"""
Zeko AI Self-Learning Intelligence Loop MVP Runner

This script demonstrates the complete self-learning intelligence loop with a web-based frontend.
"""

import logging
import sys
import json
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import Dict, Any, List

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from intelligence_loop import IntelligenceLoop, create_intelligence_loop, Decision

# --- FastAPI App Setup ---
app = FastAPI()
app.mount("/static", StaticFiles(directory="frontend"), name="static")
templates = Jinja2Templates(directory="frontend")

# --- Intelligence Loop Initialization ---
loop: IntelligenceLoop = create_intelligence_loop("data/local_memory")
loop.start()

# --- Knowledge Base Data Processor ---
class KnowledgeBaseProcessor:
    """Processes structured knowledge base data and ensures complete ingestion."""
    
    def __init__(self):
        self.ingested_data_points = 0
        self.knowledge_graph_entities = []
        self.relationships = []
        
    def process_knowledge_data(self, data: Any) -> Dict[str, Any]:
        """Process knowledge base data and extract all data points."""
        processed_data = {
            "entities": [],
            "relationships": [],
            "metadata": {},
            "data_points": 0
        }
        
        if isinstance(data, dict):
            processed_data.update(self._process_dict_data(data))
        elif isinstance(data, list):
            processed_data.update(self._process_list_data(data))
        else:
            # Handle as generic data
            processed_data["entities"].append({
                "type": "generic_data",
                "value": str(data),
                "timestamp": datetime.now().isoformat()
            })
            processed_data["data_points"] = 1
        
        self.ingested_data_points += processed_data["data_points"]
        return processed_data
    
    def _process_dict_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process dictionary data and extract all entities and relationships."""
        entities = []
        relationships = []
        data_points = 0
        
        for key, value in data.items():
            # Create entity for the key
            key_entity = {
                "type": "attribute",
                "name": key,
                "value": str(value),
                "data_type": type(value).__name__,
                "timestamp": datetime.now().isoformat()
            }
            entities.append(key_entity)
            data_points += 1
            
            # Process nested structures
            if isinstance(value, dict):
                nested_data = self._process_dict_data(value)
                entities.extend(nested_data["entities"])
                relationships.extend(nested_data["relationships"])
                data_points += nested_data["data_points"]
                
                # Create relationship between parent and nested data
                relationships.append({
                    "source": key,
                    "target": f"nested_{key}",
                    "type": "contains",
                    "timestamp": datetime.now().isoformat()
                })
                
            elif isinstance(value, list):
                list_data = self._process_list_data(value)
                entities.extend(list_data["entities"])
                relationships.extend(list_data["relationships"])
                data_points += list_data["data_points"]
                
                # Create relationship between parent and list
                relationships.append({
                    "source": key,
                    "target": f"list_{key}",
                    "type": "contains",
                    "timestamp": datetime.now().isoformat()
                })
                
            elif isinstance(value, (str, int, float, bool)):
                # Create value entity
                value_entity = {
                    "type": "value",
                    "name": f"{key}_value",
                    "value": str(value),
                    "data_type": type(value).__name__,
                    "timestamp": datetime.now().isoformat()
                }
                entities.append(value_entity)
                data_points += 1
                
                # Create relationship between key and value
                relationships.append({
                    "source": key,
                    "target": f"{key}_value",
                    "type": "has_value",
                    "timestamp": datetime.now().isoformat()
                })
        
        return {
            "entities": entities,
            "relationships": relationships,
            "data_points": data_points
        }
    
    def _process_list_data(self, data: List[Any]) -> Dict[str, Any]:
        """Process list data and extract all entities and relationships."""
        entities = []
        relationships = []
        data_points = 0
        
        for i, item in enumerate(data):
            # Create entity for list item
            item_entity = {
                "type": "list_item",
                "name": f"item_{i}",
                "value": str(item),
                "index": i,
                "data_type": type(item).__name__,
                "timestamp": datetime.now().isoformat()
            }
            entities.append(item_entity)
            data_points += 1
            
            # Process nested structures in list items
            if isinstance(item, dict):
                nested_data = self._process_dict_data(item)
                entities.extend(nested_data["entities"])
                relationships.extend(nested_data["relationships"])
                data_points += nested_data["data_points"]
                
                # Create relationship between list item and nested data
                relationships.append({
                    "source": f"item_{i}",
                    "target": f"nested_item_{i}",
                    "type": "contains",
                    "timestamp": datetime.now().isoformat()
                })
                
            elif isinstance(item, list):
                nested_list_data = self._process_list_data(item)
                entities.extend(nested_list_data["entities"])
                relationships.extend(nested_list_data["relationships"])
                data_points += nested_list_data["data_points"]
                
                # Create relationship between list item and nested list
                relationships.append({
                    "source": f"item_{i}",
                    "target": f"nested_list_{i}",
                    "type": "contains",
                    "timestamp": datetime.now().isoformat()
                })
        
        return {
            "entities": entities,
            "relationships": relationships,
            "data_points": data_points
        }

# Initialize the knowledge base processor
kb_processor = KnowledgeBaseProcessor()

# --- Pydantic Models for API ---
class ProcessInput(BaseModel):
    data: Any

class FeedbackInput(BaseModel):
    decision: Dict[str, Any]
    feedback: str
    rating: float

# --- API Endpoints ---
@app.get("/")
async def read_root(request: Request):
    """Serve the main frontend page."""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/process")
async def process_data(payload: ProcessInput):
    """Process input data and return decision and insights."""
    # First, process the data for knowledge graph ingestion
    knowledge_data = kb_processor.process_knowledge_data(payload.data)
    
    # Create comprehensive context including knowledge graph data
    context = {
        "input": payload.data,
        "knowledge_graph": knowledge_data,
        "entities_count": len(knowledge_data["entities"]),
        "relationships_count": len(knowledge_data["relationships"]),
        "total_data_points": knowledge_data["data_points"]
    }
    
    # Process through the intelligence loop
    processed_data = loop.process_input(context)
            insights = loop.learn_from_data(processed_data)
            
    # Make decision with enhanced context
            decision = loop.make_decision(context)
            
    return {
        "decision": decision.__dict__,
        "insights": [insight.__dict__ for insight in insights],
        "knowledge_graph": {
            "entities_ingested": len(knowledge_data["entities"]),
            "relationships_created": len(knowledge_data["relationships"]),
            "total_data_points": knowledge_data["data_points"],
            "sample_entities": knowledge_data["entities"][:5],  # Show first 5 entities
            "sample_relationships": knowledge_data["relationships"][:5]  # Show first 5 relationships
        }
    }

@app.post("/api/feedback")
async def collect_feedback(payload: FeedbackInput):
    """Collect feedback for a given decision."""
    decision_obj = Decision(**payload.decision)
    loop.collect_feedback(decision_obj, payload.feedback, payload.rating)
    return {"status": "success"}

@app.get("/api/knowledge-stats")
async def get_knowledge_stats():
    """Get knowledge base statistics."""
    return {
        "total_ingested_data_points": kb_processor.ingested_data_points,
        "total_entities": len(kb_processor.knowledge_graph_entities),
        "total_relationships": len(kb_processor.relationships)
    }

# --- Main Entry Point ---
if __name__ == "__main__":
    import uvicorn
    print("🚀 Zeko AI MVP is running!")
    print("📈 Navigate to http://127.0.0.1:8000 to use the web interface.")
    uvicorn.run(app, host="127.0.0.1", port=8000)