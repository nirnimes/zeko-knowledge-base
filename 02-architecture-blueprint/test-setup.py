# Test Setup Script for The Brain
# This script checks if everything is set up correctly

import sys
import os

def test_python():
    """Test if Python is installed and working"""
    print("🐍 Testing Python...")
    try:
        version = sys.version
        print(f"✅ Python is working! Version: {version.split()[0]}")
        return True
    except Exception as e:
        print(f"❌ Python error: {e}")
        return False

def test_graphiti():
    """Test if Graphiti is installed"""
    print("📦 Testing Graphiti installation...")
    try:
        from graphiti_core import Graphiti
        print("✅ Graphiti is installed!")
        return True
    except ImportError as e:
        print("❌ Graphiti is not installed!")
        print("Please run: pip install graphiti-core[openai]")
        return False

def test_config():
    """Test if configuration file exists and has required fields"""
    print("⚙️ Testing configuration...")
    try:
        from config import *
        print("✅ Configuration file found!")
        
        # Check if required fields are filled in
        issues = []
        
        if DATABASE_URL == "YOUR_NEO4J_URL_HERE":
            issues.append("DATABASE_URL not set")
        
        if DATABASE_PASSWORD == "YOUR_PASSWORD_HERE":
            issues.append("DATABASE_PASSWORD not set")
        
        if OPENAI_API_KEY == "YOUR_OPENAI_API_KEY_HERE":
            issues.append("OPENAI_API_KEY not set")
        
        if issues:
            print("❌ Configuration issues found:")
            for issue in issues:
                print(f"   - {issue}")
            print("Please update config.py with your information")
            return False
        else:
            print("✅ All configuration fields are set!")
            return True
            
    except ImportError:
        print("❌ Configuration file (config.py) not found!")
        print("Please make sure config.py exists in the same folder")
        return False

def test_database_connection():
    """Test if we can connect to the database"""
    print("🗄️ Testing database connection...")
    try:
        from config import DATABASE_URL, DATABASE_USERNAME, DATABASE_PASSWORD
        from graphiti_core import Graphiti
        
        # Try to create a simple connection
        brain = Graphiti(
            DATABASE_URL,
            DATABASE_USERNAME,
            DATABASE_PASSWORD
        )
        print("✅ Database connection successful!")
        return True
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        print("Please check your database URL, username, and password")
        return False

def test_openai_connection():
    """Test if we can connect to OpenAI"""
    print("🤖 Testing OpenAI connection...")
    try:
        from config import OPENAI_API_KEY
        from graphiti_core.llm_client.openai_client import OpenAIClient, LLMConfig
        
        # Try to create a simple client
        llm_config = LLMConfig(
            api_key=OPENAI_API_KEY,
            model="gpt-4o-mini"
        )
        client = OpenAIClient(config=llm_config)
        print("✅ OpenAI connection successful!")
        return True
        
    except Exception as e:
        print(f"❌ OpenAI connection failed: {e}")
        print("Please check your OpenAI API key and make sure you have credits")
        return False

def main():
    """Run all tests"""
    print("🧪 Running setup tests for The Brain...")
    print("=" * 50)
    
    tests = [
        ("Python", test_python),
        ("Graphiti", test_graphiti),
        ("Configuration", test_config),
        ("Database", test_database_connection),
        ("OpenAI", test_openai_connection)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- Testing {test_name} ---")
        if test_func():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! You're ready to build The Brain!")
        print("\nNext steps:")
        print("1. Run: python build-the-brain-simple.py")
        print("2. Watch The Brain get built and taught!")
    else:
        print("❌ Some tests failed. Please fix the issues above and try again.")
        print("\nCommon fixes:")
        print("- Install missing tools: pip install graphiti-core[openai]")
        print("- Update config.py with your database and API information")
        print("- Make sure your database is running and accessible")
        print("- Make sure your OpenAI account has credits")

if __name__ == "__main__":
    main() 