"""
Main application entry point for Zeko AI Pipeline Intelligence System.

This script initializes and runs the complete pipeline intelligence system
with knowledge graph integration, pattern recognition, and monitoring.
"""

import asyncio
import logging
import sys
from pathlib import Path
from typing import Dict, Any

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.knowledge_graph.graphiti_brain import ZekoBrainGraphiti
from src.data_ingestion.pipeline_processor import ZekoPipelineProcessor
from src.monitoring.pipeline_monitor import ZekoPipelineMonitor
from config import load_config, validate_config

async def main():
    """Main application entry point."""
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('zeko_pipeline_intelligence.log')
        ]
    )
    logger = logging.getLogger(__name__)
    
    try:
        # Load and validate configuration
        logger.info("Loading configuration...")
        config = load_config()
        
        if not validate_config(config):
            logger.error("Configuration validation failed. Please check your settings.")
            return
        
        logger.info("Configuration loaded successfully")
        
        # Initialize components
        logger.info("Initializing Zeko AI Pipeline Intelligence System...")
        
        # Initialize the knowledge graph brain
        logger.info("Initializing Graphiti brain...")
        brain = ZekoBrainGraphiti(config)
        logger.info("Graphiti brain initialized successfully")
        
        # Initialize the pipeline processor
        logger.info("Initializing pipeline processor...")
        processor = ZekoPipelineProcessor(brain)
        logger.info("Pipeline processor initialized successfully")
        
        # Initialize the pipeline monitor
        logger.info("Initializing pipeline monitor...")
        monitor = ZekoPipelineMonitor(processor, config)
        logger.info("Pipeline monitor initialized successfully")
        
        # Validate data paths
        logger.info("Validating data paths...")
        path_validation = monitor.validate_data_paths()
        for path_name, is_valid in path_validation.items():
            if is_valid:
                logger.info(f"✓ {path_name} is valid")
            else:
                logger.warning(f"✗ {path_name} is invalid or missing")
        
        # Display system status
        logger.info("=== Zeko AI Pipeline Intelligence System Status ===")
        logger.info(f"Database URL: {config['DATABASE_URL']}")
        logger.info(f"LLM Model: {config['LLM_MODEL']}")
        logger.info(f"Embedding Model: {config['EMBEDDING_MODEL']}")
        logger.info(f"Monitoring Interval: {config['MONITORING_INTERVAL']} minutes")
        logger.info(f"Applicant Data Path: {config['APPLICANT_DATA_PATH']}")
        logger.info(f"Interview Data Path: {config['INTERVIEW_DATA_PATH']}")
        logger.info("==================================================")
        
        # Start monitoring
        logger.info("Starting pipeline monitoring...")
        await monitor.start_monitoring(interval_minutes=config['MONITORING_INTERVAL'])
        
    except KeyboardInterrupt:
        logger.info("Received interrupt signal, shutting down...")
        if 'monitor' in locals():
            monitor.stop_monitoring()
        logger.info("System shutdown complete")
        
    except Exception as e:
        logger.error(f"Fatal error in main application: {e}")
        raise

async def test_system():
    """Test the system with sample data."""
    logger = logging.getLogger(__name__)
    
    try:
        # Load configuration
        config = load_config()
        
        # Initialize components
        brain = ZekoBrainGraphiti(config)
        processor = ZekoPipelineProcessor(brain)
        
        # Test with sample data
        sample_applicant_data = {
            "data": {
                "applicants": [
                    {
                        "candidateId": "test_001",
                        "name": "John Doe",
                        "email": "john.doe@example.com",
                        "phone": "+1234567890",
                        "status": "Attempted",
                        "isShortlisted": True,
                        "isScheduled": True,
                        "interviewAttempted": True,
                        "mustHaveMatched": 8,
                        "mustHaveTotal": 10,
                        "couldHaveMatched": 6,
                        "couldHaveTotal": 8,
                        "redFlagsMatched": 0,
                        "redFlagsTotal": 2,
                        "expectedCTC": "50000",
                        "earliestStartDate": "2025-01-15",
                        "currentLocation": "New York",
                        "permanentLocation": "California",
                        "createdAt": "2025-01-01T10:00:00Z",
                        "interviewStartDateTime": "2025-01-05T14:00:00Z",
                        "interviewEndDateTime": "2025-01-05T15:00:00Z"
                    }
                ]
            }
        }
        
        sample_interview_data = {
            "data": {
                "responses": [
                    {
                        "responseId": "resp_001",
                        "candidateId": "test_001",
                        "candidateName": "John Doe",
                        "score": 85,
                        "status": "Completed",
                        "questionAttempted": 10,
                        "timeTaken": 45,
                        "param1": 8,
                        "param2": 7,
                        "param3": 9,
                        "param4": 8,
                        "param5": 7,
                        "param6": 8,
                        "param8": 9,
                        "param10": 8,
                        "pronunciation": 8.5,
                        "fluency": 8.0,
                        "communicationScore": 8.2,
                        "cvPercentile": 85,
                        "cvSkills": "Python, Machine Learning, Data Analysis",
                        "hrScreeningMatchPercentage": 90,
                        "hrScreeningFit": "Good",
                        "attemptType": "First",
                        "attemptCount": 1,
                        "screenLeaveCount": 0,
                        "cheatingProbability": "Low",
                        "interviewStartDateTime": "2025-01-05T14:00:00Z"
                    }
                ]
            }
        }
        
        # Process sample data
        logger.info("Testing with sample applicant data...")
        applicant_result = await processor.process_applicant_pipeline(sample_applicant_data)
        logger.info(f"Applicant processing result: {applicant_result.processed_count} processed, {len(applicant_result.errors)} errors")
        
        logger.info("Testing with sample interview data...")
        interview_result = await processor.process_interview_pipeline(sample_interview_data)
        logger.info(f"Interview processing result: {interview_result.processed_count} processed, {len(interview_result.errors)} errors")
        
        # Test knowledge graph queries
        logger.info("Testing knowledge graph queries...")
        analytics = await brain.get_pipeline_analytics()
        logger.info(f"Retrieved {len(analytics)} analytics queries")
        
        pattern_summary = await brain.get_pattern_summary()
        logger.info(f"Retrieved {len(pattern_summary)} pattern summaries")
        
        # Display processing stats
        brain_stats = brain.get_processing_stats()
        processor_stats = processor.get_processing_stats()
        
        logger.info("=== Test Results ===")
        logger.info(f"Brain Stats: {brain_stats}")
        logger.info(f"Processor Stats: {processor_stats}")
        logger.info("===================")
        
        logger.info("System test completed successfully!")
        
    except Exception as e:
        logger.error(f"Error during system test: {e}")
        raise

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Zeko AI Pipeline Intelligence System")
    parser.add_argument("--test", action="store_true", help="Run system test with sample data")
    parser.add_argument("--monitor", action="store_true", help="Start monitoring mode (default)")
    
    args = parser.parse_args()
    
    if args.test:
        print("🧪 Running Zeko AI Pipeline Intelligence System Test...")
        asyncio.run(test_system())
    else:
        print("🚀 Starting Zeko AI Pipeline Intelligence System...")
        asyncio.run(main()) 