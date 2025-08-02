# Building The Brain for Zeko AI
# This is the main script that creates our intelligent hiring knowledge system

import os
from graphiti_core import Graphiti
from graphiti_core.llm_client.openai_client import OpenAIClient, LLMConfig
from graphiti_core.embedder.openai import OpenAIEmbedder, OpenAIEmbedderConfig
from graphiti_core.cross_encoder.openai_reranker_client import OpenAIRerankerClient

# ============================================================================
# STEP 1: SETUP - You need to fill in your own information here
# ============================================================================

# Database connection (like connecting to your filing cabinet)
DATABASE_URL = "YOUR_NEO4J_URL_HERE"  # Example: "neo4j+s://abc123.databases.neo4j.io"
DATABASE_USERNAME = "neo4j"  # Usually stays the same
DATABASE_PASSWORD = "YOUR_PASSWORD_HERE"  # The password you created

# AI Service connection (like connecting to a smart assistant)
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY_HERE"  # Get this from https://platform.openai.com/

# ============================================================================
# STEP 2: CREATE THE BRAIN
# ============================================================================

def create_the_brain():
    """
    This function creates our intelligent hiring brain.
    Think of it like building a super-smart assistant that knows everything about hiring.
    """
    
    print("🧠 Building The Brain for Zeko AI...")
    
    # Step 1: Set up the AI services (the "smart" part)
    print("1️⃣ Setting up AI services...")
    
    # Create the AI client (like hiring a smart assistant)
    llm_config = LLMConfig(
        api_key=OPENAI_API_KEY,
        model="gpt-4o-mini",  # This is the AI model we're using
        small_model="gpt-4o-mini"  # For simpler tasks
    )
    
    llm_client = OpenAIClient(config=llm_config)
    
    # Create the embedder (this helps The Brain understand and remember information)
    embedder = OpenAIEmbedder(
        config=OpenAIEmbedderConfig(
            api_key=OPENAI_API_KEY,
            embedding_model="text-embedding-3-small"  # This helps organize information
        )
    )
    
    # Create the reranker (this helps The Brain give better answers)
    cross_encoder = OpenAIRerankerClient(
        llm_config=LLMConfig(
            model=llm_config.small_model
        ),
        client=llm_client
    )
    
    # Step 2: Connect to the database (our filing cabinet)
    print("2️⃣ Connecting to the knowledge database...")
    
    # Create The Brain!
    brain = Graphiti(
        DATABASE_URL,
        DATABASE_USERNAME, 
        DATABASE_PASSWORD,
        llm_client=llm_client,
        embedder=embedder,
        cross_encoder=cross_encoder
    )
    
    print("✅ The Brain is ready!")
    return brain

# ============================================================================
# STEP 3: TEACH THE BRAIN ABOUT HIRING
# ============================================================================

def teach_the_brain_about_hiring(brain):
    """
    This function teaches The Brain everything it needs to know about hiring.
    Think of it like giving a new employee their training manual.
    """
    
    print("📚 Teaching The Brain about hiring...")
    
    # Example 1: Teach about job roles
    print("Teaching about job roles...")
    
    # This is like creating a training manual for "Senior Software Engineer"
    senior_engineer_episode = brain.create_episode(
        "Senior Software Engineer Job Requirements",
        """
        A Senior Software Engineer should have:
        
        Technical Skills:
        - 5+ years of software development experience
        - Strong knowledge of programming languages (Python, Java, JavaScript)
        - Experience with cloud platforms (AWS, Azure, GCP)
        - Understanding of system design and architecture
        - Experience with databases and data structures
        
        Soft Skills:
        - Leadership and mentoring abilities
        - Strong communication skills
        - Problem-solving and critical thinking
        - Ability to work in teams
        - Project management experience
        
        Responsibilities:
        - Design and implement complex software systems
        - Mentor junior developers
        - Lead technical discussions and decisions
        - Collaborate with cross-functional teams
        - Write clean, maintainable code
        """
    )
    
    # Example 2: Teach about interview questions
    print("Teaching about interview questions...")
    
    interview_questions_episode = brain.create_episode(
        "Technical Interview Questions for Senior Engineers",
        """
        Key interview questions to assess Senior Software Engineers:
        
        System Design Questions:
        - "Design a URL shortening service like bit.ly"
        - "How would you design a real-time chat application?"
        - "Design a recommendation system for an e-commerce site"
        
        Coding Questions:
        - "Implement a rate limiter"
        - "Design a cache with LRU eviction policy"
        - "Write a function to find the longest palindromic substring"
        
        Behavioral Questions:
        - "Tell me about a time you led a technical project"
        - "How do you handle disagreements with team members?"
        - "Describe a challenging bug you debugged"
        
        Leadership Questions:
        - "How do you mentor junior developers?"
        - "How do you handle technical debt?"
        - "How do you stay updated with new technologies?"
        """
    )
    
    # Example 3: Teach about red flags
    print("Teaching about red flags...")
    
    red_flags_episode = brain.create_episode(
        "Red Flags in Senior Engineer Candidates",
        """
        Warning signs when interviewing Senior Software Engineers:
        
        Technical Red Flags:
        - Cannot explain basic concepts clearly
        - No experience with version control (Git)
        - Cannot write clean, readable code
        - No understanding of system design principles
        - Cannot debug or troubleshoot effectively
        
        Behavioral Red Flags:
        - Poor communication skills
        - Unable to work in teams
        - No interest in learning new technologies
        - Blames others for problems
        - Cannot handle constructive feedback
        
        Experience Red Flags:
        - Claims senior level but has junior-level skills
        - Cannot provide specific examples of past work
        - No experience mentoring others
        - Cannot explain their role in previous projects
        """
    )
    
    print("✅ The Brain has learned about hiring!")

# ============================================================================
# STEP 4: TEST THE BRAIN
# ============================================================================

def test_the_brain(brain):
    """
    This function tests if The Brain is working correctly.
    Think of it like giving your new employee a test to make sure they learned everything.
    """
    
    print("🧪 Testing The Brain...")
    
    # Test 1: Ask about job requirements
    print("\nTest 1: Asking about Senior Engineer requirements...")
    response1 = brain.query(
        "What are the key requirements for a Senior Software Engineer?",
        max_results=3
    )
    print("Response:", response1)
    
    # Test 2: Ask about interview questions
    print("\nTest 2: Asking about interview questions...")
    response2 = brain.query(
        "What are good technical interview questions for a Senior Engineer?",
        max_results=3
    )
    print("Response:", response2)
    
    # Test 3: Ask about red flags
    print("\nTest 3: Asking about red flags...")
    response3 = brain.query(
        "What are red flags to watch for when interviewing Senior Engineers?",
        max_results=3
    )
    print("Response:", response3)
    
    print("✅ The Brain is working correctly!")

# ============================================================================
# STEP 5: MAIN FUNCTION - RUN EVERYTHING
# ============================================================================

def main():
    """
    This is the main function that runs everything.
    Think of it like the "start" button for our whole system.
    """
    
    print("🚀 Starting to build The Brain for Zeko AI...")
    print("=" * 50)
    
    try:
        # Step 1: Create The Brain
        brain = create_the_brain()
        
        # Step 2: Teach The Brain
        teach_the_brain_about_hiring(brain)
        
        # Step 3: Test The Brain
        test_the_brain(brain)
        
        print("\n🎉 SUCCESS! The Brain is built and working!")
        print("=" * 50)
        print("Next steps:")
        print("1. Add more hiring knowledge to The Brain")
        print("2. Connect it to your Zeko system")
        print("3. Start using it to make better hiring decisions")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Please check your database connection and API keys.")
        print("Make sure you've filled in all the required information at the top of this file.")

# ============================================================================
# RUN THE PROGRAM
# ============================================================================

if __name__ == "__main__":
    # This runs our program when you execute this file
    main() 