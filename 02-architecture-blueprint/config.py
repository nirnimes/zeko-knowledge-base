# Configuration file for The Brain
# This file stores your private information like API keys and database passwords
# IMPORTANT: Never share this file publicly!

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

# Neo4j Database Settings
# Get these from your Neo4j database (cloud or local)

DATABASE_URL = "YOUR_NEO4J_URL_HERE"
# Examples:
# - Cloud: "neo4j+s://abc123.databases.neo4j.io"
# - Local: "bolt://localhost:7687"

DATABASE_USERNAME = "neo4j"  # Usually stays the same

DATABASE_PASSWORD = "YOUR_PASSWORD_HERE"
# This is the password you created when setting up your database

# ============================================================================
# AI SERVICE CONFIGURATION
# ============================================================================

# OpenAI Settings (if using OpenAI)
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY_HERE"
# Get this from: https://platform.openai.com/api-keys

# Azure OpenAI Settings (if using Azure instead)
AZURE_OPENAI_API_KEY = "YOUR_AZURE_API_KEY_HERE"
AZURE_OPENAI_ENDPOINT = "YOUR_AZURE_ENDPOINT_HERE"
AZURE_OPENAI_DEPLOYMENT_NAME = "YOUR_DEPLOYMENT_NAME_HERE"

# Google Gemini Settings (if using Google instead)
GOOGLE_API_KEY = "YOUR_GOOGLE_API_KEY_HERE"

# ============================================================================
# AI MODEL CONFIGURATION
# ============================================================================

# Which AI model to use for different tasks
LLM_MODEL = "gpt-4o-mini"  # Main AI model for complex thinking
SMALL_MODEL = "gpt-4o-mini"  # Smaller model for simple tasks
EMBEDDING_MODEL = "text-embedding-3-small"  # Model for understanding text

# ============================================================================
# SYSTEM CONFIGURATION
# ============================================================================

# How many results to return when asking questions
MAX_RESULTS = 5

# How much information to remember
MAX_MEMORY_SIZE = 1000

# ============================================================================
# SECURITY NOTES
# ============================================================================

"""
IMPORTANT SECURITY INFORMATION:

1. NEVER share this file publicly
2. NEVER commit this file to public repositories
3. Keep your API keys and passwords private
4. Use environment variables in production

To use environment variables instead of this file:
- Set DATABASE_URL as an environment variable
- Set OPENAI_API_KEY as an environment variable
- etc.

Example (in your terminal):
export DATABASE_URL="your-database-url"
export OPENAI_API_KEY="your-api-key"
"""

# ============================================================================
# TESTING CONFIGURATION
# ============================================================================

# Set to True to run in test mode (uses less resources)
TEST_MODE = False

# Set to True to enable debug logging
DEBUG_MODE = True 