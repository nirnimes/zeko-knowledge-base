"""
Configuration management for Zeko AI Pipeline Intelligence System.
Handles environment variables, database connections, and system settings.
"""

import os
from typing import Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def load_config() -> Dict[str, Any]:
    """
    Load configuration from environment variables with sensible defaults.
    
    Returns:
        Dict containing all configuration parameters
    """
    return {
        # Database Configuration
        "DATABASE_URL": os.getenv("NEO4J_URL", "bolt://localhost:7687"),
        "DATABASE_USERNAME": os.getenv("NEO4J_USERNAME", "neo4j"),
        "DATABASE_PASSWORD": os.getenv("NEO4J_PASSWORD", "password"),
        
        # OpenAI Configuration
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "LLM_MODEL": os.getenv("LLM_MODEL", "gpt-4o-mini"),
        "SMALL_MODEL": os.getenv("SMALL_MODEL", "gpt-4o-mini"),
        "EMBEDDING_MODEL": os.getenv("EMBEDDING_MODEL", "text-embedding-3-small"),
        
        # Data Paths
        "APPLICANT_DATA_PATH": os.getenv("APPLICANT_DATA_PATH", "./data/raw/applicants/"),
        "INTERVIEW_DATA_PATH": os.getenv("INTERVIEW_DATA_PATH", "./data/raw/interviews/"),
        "PROCESSED_DATA_PATH": os.getenv("PROCESSED_DATA_PATH", "./data/processed/"),
        "KNOWLEDGE_GRAPH_PATH": os.getenv("KNOWLEDGE_GRAPH_PATH", "./data/knowledge_graph/"),
        
        # Processing Configuration
        "MONITORING_INTERVAL": int(os.getenv("MONITORING_INTERVAL", "5")),
        "MAX_RESULTS": int(os.getenv("MAX_RESULTS", "10")),
        "BATCH_SIZE": int(os.getenv("BATCH_SIZE", "100")),
        "MAX_RETRIES": int(os.getenv("MAX_RETRIES", "3")),
        
        # Pattern Recognition Configuration
        "SIMILARITY_THRESHOLD": float(os.getenv("SIMILARITY_THRESHOLD", "0.7")),
        "MIN_PATTERN_FREQUENCY": int(os.getenv("MIN_PATTERN_FREQUENCY", "2")),
        "MAX_PATTERNS": int(os.getenv("MAX_PATTERNS", "100")),
        
        # Logging Configuration
        "LOG_LEVEL": os.getenv("LOG_LEVEL", "INFO"),
        "LOG_FORMAT": os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"),
        
        # Performance Configuration
        "MAX_CONCURRENT_PROCESSES": int(os.getenv("MAX_CONCURRENT_PROCESSES", "4")),
        "CACHE_TTL": int(os.getenv("CACHE_TTL", "3600")),
        
        # Feature Flags
        "ENABLE_REAL_TIME_PROCESSING": os.getenv("ENABLE_REAL_TIME_PROCESSING", "true").lower() == "true",
        "ENABLE_PATTERN_DISCOVERY": os.getenv("ENABLE_PATTERN_DISCOVERY", "true").lower() == "true",
        "ENABLE_ANOMALY_DETECTION": os.getenv("ENABLE_ANOMALY_DETECTION", "true").lower() == "true",
        
        # Alerting Configuration
        "ALERT_EMAIL": os.getenv("ALERT_EMAIL"),
        "ALERT_WEBHOOK_URL": os.getenv("ALERT_WEBHOOK_URL"),
        
        # Development Configuration
        "DEBUG_MODE": os.getenv("DEBUG_MODE", "false").lower() == "true",
        "TEST_MODE": os.getenv("TEST_MODE", "false").lower() == "true",
    }

def validate_config(config: Dict[str, Any]) -> bool:
    """
    Validate configuration parameters.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        True if configuration is valid, False otherwise
    """
    required_fields = [
        "OPENAI_API_KEY",
        "DATABASE_URL",
        "DATABASE_USERNAME", 
        "DATABASE_PASSWORD"
    ]
    
    missing_fields = []
    for field in required_fields:
        if not config.get(field):
            missing_fields.append(field)
    
    if missing_fields:
        print(f"Missing required configuration fields: {missing_fields}")
        return False
    
    # Validate paths exist or can be created
    paths_to_check = [
        "APPLICANT_DATA_PATH",
        "INTERVIEW_DATA_PATH", 
        "PROCESSED_DATA_PATH",
        "KNOWLEDGE_GRAPH_PATH"
    ]
    
    for path_key in paths_to_check:
        path = Path(config[path_key])
        if not path.exists():
            try:
                path.mkdir(parents=True, exist_ok=True)
                print(f"Created directory: {path}")
            except Exception as e:
                print(f"Error creating directory {path}: {e}")
                return False
    
    return True

def get_database_config(config: Dict[str, Any]) -> Dict[str, str]:
    """
    Extract database configuration from main config.
    
    Args:
        config: Main configuration dictionary
        
    Returns:
        Database configuration dictionary
    """
    return {
        "url": config["DATABASE_URL"],
        "username": config["DATABASE_USERNAME"],
        "password": config["DATABASE_PASSWORD"]
    }

def get_openai_config(config: Dict[str, Any]) -> Dict[str, str]:
    """
    Extract OpenAI configuration from main config.
    
    Args:
        config: Main configuration dictionary
        
    Returns:
        OpenAI configuration dictionary
    """
    return {
        "api_key": config["OPENAI_API_KEY"],
        "llm_model": config["LLM_MODEL"],
        "small_model": config["SMALL_MODEL"],
        "embedding_model": config["EMBEDDING_MODEL"]
    }

def get_processing_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract processing configuration from main config.
    
    Args:
        config: Main configuration dictionary
        
    Returns:
        Processing configuration dictionary
    """
    return {
        "monitoring_interval": config["MONITORING_INTERVAL"],
        "max_results": config["MAX_RESULTS"],
        "batch_size": config["BATCH_SIZE"],
        "max_retries": config["MAX_RETRIES"],
        "max_concurrent_processes": config["MAX_CONCURRENT_PROCESSES"]
    }

def get_pattern_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract pattern recognition configuration from main config.
    
    Args:
        config: Main configuration dictionary
        
    Returns:
        Pattern recognition configuration dictionary
    """
    return {
        "similarity_threshold": config["SIMILARITY_THRESHOLD"],
        "min_pattern_frequency": config["MIN_PATTERN_FREQUENCY"],
        "max_patterns": config["MAX_PATTERNS"]
    }

def get_feature_flags(config: Dict[str, Any]) -> Dict[str, bool]:
    """
    Extract feature flags from main config.
    
    Args:
        config: Main configuration dictionary
        
    Returns:
        Feature flags dictionary
    """
    return {
        "enable_real_time_processing": config["ENABLE_REAL_TIME_PROCESSING"],
        "enable_pattern_discovery": config["ENABLE_PATTERN_DISCOVERY"],
        "enable_anomaly_detection": config["ENABLE_ANOMALY_DETECTION"],
        "debug_mode": config["DEBUG_MODE"],
        "test_mode": config["TEST_MODE"]
    } 