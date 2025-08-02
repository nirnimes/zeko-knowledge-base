# Building The Brain for Zeko AI - Simple Version
# This is an easier version for people new to coding

import os
import sys

# First, let's check if we have all the tools we need
try:
    from graphiti_core import Graphiti
    from graphiti_core.llm_client.openai_client import OpenAIClient, LLMConfig
    from graphiti_core.embedder.openai import OpenAIEmbedder, OpenAIEmbedderConfig
    from graphiti_core.cross_encoder.openai_reranker_client import OpenAIRerankerClient
    print("✅ All required tools are installed!")
except ImportError as e:
    print("❌ Missing required tools!")
    print("Please run: pip install graphiti-core[openai]")
    print(f"Error: {e}")
    sys.exit(1)

# Import our configuration
try:
    from config import *
    print("✅ Configuration loaded!")
except ImportError:
    print("❌ Configuration file not found!")
    print("Please make sure 'config.py' exists in the same folder")
    sys.exit(1)

def check_configuration():
    """
    Check if all the required information is filled in
    """
    print("🔍 Checking your configuration...")
    
    # Check database settings
    if DATABASE_URL == "YOUR_NEO4J_URL_HERE":
        print("❌ Please set your DATABASE_URL in config.py")
        return False
    
    if DATABASE_PASSWORD == "YOUR_PASSWORD_HERE":
        print("❌ Please set your DATABASE_PASSWORD in config.py")
        return False
    
    # Check AI settings
    if OPENAI_API_KEY == "YOUR_OPENAI_API_KEY_HERE":
        print("❌ Please set your OPENAI_API_KEY in config.py")
        return False
    
    print("✅ Configuration looks good!")
    return True

def create_the_brain():
    """
    Create our intelligent hiring brain
    """
    print("🧠 Building The Brain...")
    
    try:
        # Set up the AI services
        print("1️⃣ Setting up AI services...")
        
        llm_config = LLMConfig(
            api_key=OPENAI_API_KEY,
            model=LLM_MODEL,
            small_model=SMALL_MODEL
        )
        
        llm_client = OpenAIClient(config=llm_config)
        
        embedder = OpenAIEmbedder(
            config=OpenAIEmbedderConfig(
                api_key=OPENAI_API_KEY,
                embedding_model=EMBEDDING_MODEL
            )
        )
        
        cross_encoder = OpenAIRerankerClient(
            llm_config=LLMConfig(model=SMALL_MODEL),
            client=llm_client
        )
        
        # Connect to the database
        print("2️⃣ Connecting to database...")
        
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
        
    except Exception as e:
        print(f"❌ Error creating The Brain: {e}")
        print("Please check your database connection and API keys")
        return None

def teach_basic_hiring_knowledge(brain):
    """
    Teach The Brain the basics about hiring
    """
    print("📚 Teaching The Brain about hiring...")
    
    try:
        # Teach about different job roles
        roles_episode = brain.create_episode(
            "Software Engineering Job Roles",
            """
            Different levels of software engineers:
            
            Junior Software Engineer (0-2 years):
            - Basic programming skills
            - Learning from senior developers
            - Working on smaller features
            - Need mentorship and guidance
            
            Mid-level Software Engineer (2-5 years):
            - Independent feature development
            - Code review participation
            - Some mentoring of juniors
            - System design understanding
            
            Senior Software Engineer (5+ years):
            - Technical leadership
            - System architecture design
            - Mentoring team members
            - Project planning and execution
            
            Staff/Principal Engineer (8+ years):
            - Technical strategy
            - Cross-team architecture
            - Mentoring senior engineers
            - Technical decision making
            """
        )
        
        # Teach about interview process
        interview_episode = brain.create_episode(
            "Hiring Interview Process",
            """
            Standard hiring process steps:
            
            1. Resume Screening:
            - Check for required skills
            - Verify experience level
            - Look for red flags
            
            2. Phone Screen:
            - Basic technical questions
            - Communication assessment
            - Culture fit evaluation
            
            3. Technical Interview:
            - Coding problems
            - System design questions
            - Problem-solving approach
            
            4. Behavioral Interview:
            - Past experience examples
            - Teamwork assessment
            - Leadership potential
            
            5. Final Interview:
            - Team fit evaluation
            - Career goals discussion
            - Offer discussion
            """
        )
        
        # Teach about evaluation criteria
        evaluation_episode = brain.create_episode(
            "Candidate Evaluation Criteria",
            """
            Key factors to evaluate candidates:
            
            Technical Skills:
            - Programming language proficiency
            - System design understanding
            - Problem-solving ability
            - Code quality and best practices
            
            Soft Skills:
            - Communication effectiveness
            - Team collaboration
            - Learning ability
            - Leadership potential
            
            Experience Alignment:
            - Relevant industry experience
            - Project complexity handled
            - Team size and role
            - Technology stack familiarity
            
            Culture Fit:
            - Company values alignment
            - Work style compatibility
            - Growth mindset
            - Adaptability
            """
        )
        
        print("✅ Basic hiring knowledge taught!")
        
    except Exception as e:
        print(f"❌ Error teaching The Brain: {e}")
        return False
    
    return True

def test_basic_queries(brain):
    """
    Test if The Brain can answer basic questions
    """
    print("🧪 Testing The Brain...")
    
    test_questions = [
        "What are the different levels of software engineers?",
        "What is the typical hiring process?",
        "What should I look for when evaluating candidates?"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f"\nTest {i}: {question}")
        try:
            response = brain.query(question, max_results=2)
            print(f"Response: {response}")
        except Exception as e:
            print(f"❌ Error getting response: {e}")
    
    print("✅ Testing complete!")

def main():
    """
    Main function to run everything
    """
    print("🚀 Starting to build The Brain for Zeko AI...")
    print("=" * 60)
    
    # Step 1: Check configuration
    if not check_configuration():
        print("\n❌ Please fix the configuration issues above and try again.")
        return
    
    # Step 2: Create The Brain
    brain = create_the_brain()
    if brain is None:
        print("\n❌ Failed to create The Brain. Please check your setup.")
        return
    
    # Step 3: Teach The Brain
    if not teach_basic_hiring_knowledge(brain):
        print("\n❌ Failed to teach The Brain. Please check your AI service.")
        return
    
    # Step 4: Test The Brain
    test_basic_queries(brain)
    
    print("\n🎉 SUCCESS! The Brain is working!")
    print("=" * 60)
    print("What you can do next:")
    print("1. Add more specific hiring knowledge")
    print("2. Connect this to your Zeko system")
    print("3. Start asking The Brain questions about hiring")
    print("4. Use it to improve your hiring decisions")

if __name__ == "__main__":
    main() 