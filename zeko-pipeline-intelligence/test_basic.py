"""
Basic test for Zeko AI Pipeline Intelligence System.
Tests core functionality without requiring external services.
"""

import sys
import asyncio
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.utils.helpers import setup_logging, validate_email, validate_phone
from config import load_config

def test_helpers():
    """Test helper functions."""
    print("🧪 Testing helper functions...")
    
    try:
        # Test email validation
        assert validate_email("test@example.com") == True
        assert validate_email("invalid-email") == False
        
        # Test phone validation
        assert validate_phone("+1234567890") == True
        assert validate_phone("123-456-7890") == True
        assert validate_phone("123") == False
        
        print("✅ Helper functions test passed!")
        return True
    except Exception as e:
        print(f"❌ Helper functions test failed: {e}")
        return False

def test_config():
    """Test configuration loading."""
    print("🧪 Testing configuration...")
    
    try:
        config = load_config()
        print(f"✅ Configuration loaded successfully")
        print(f"   - Database URL: {config.get('DATABASE_URL', 'Not set')}")
        print(f"   - LLM Model: {config.get('LLM_MODEL', 'Not set')}")
        print(f"   - Monitoring Interval: {config.get('MONITORING_INTERVAL', 'Not set')}")
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False
    
    return True

def test_directory_structure():
    """Test that required directories exist."""
    print("🧪 Testing directory structure...")
    
    required_dirs = [
        "src",
        "src/data_ingestion",
        "src/knowledge_graph", 
        "src/pattern_recognition",
        "src/insights",
        "src/monitoring",
        "src/utils",
        "data",
        "data/raw",
        "data/processed",
        "data/knowledge_graph",
        "tests"
    ]
    
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"✅ {dir_path} exists")
        else:
            print(f"❌ {dir_path} missing")
            return False
    
    return True

def test_imports():
    """Test that all modules can be imported."""
    print("🧪 Testing module imports...")
    
    try:
        # Test basic imports that don't require external dependencies
        from src.utils.helpers import setup_logging
        print("✅ Basic module imports successful")
        
        # Test imports that might fail due to missing dependencies
        try:
            from src.knowledge_graph.graphiti_brain import ZekoBrainGraphiti
            print("✅ Graphiti brain import successful")
        except ImportError as e:
            print(f"⚠️  Graphiti brain import failed (expected without dependencies): {e}")
        
        try:
            from src.data_ingestion.pipeline_processor import ZekoPipelineProcessor
            print("✅ Pipeline processor import successful")
        except ImportError as e:
            print(f"⚠️  Pipeline processor import failed (expected without dependencies): {e}")
        
        try:
            from src.monitoring.pipeline_monitor import ZekoPipelineMonitor
            print("✅ Pipeline monitor import successful")
        except ImportError as e:
            print(f"⚠️  Pipeline monitor import failed (expected without dependencies): {e}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Critical import test failed: {e}")
        return False

def test_file_structure():
    """Test that key files exist."""
    print("🧪 Testing file structure...")
    
    required_files = [
        "config.py",
        "main.py",
        "requirements.txt",
        "README.md",
        ".cursorrules",
        "src/knowledge_graph/graphiti_brain.py",
        "src/data_ingestion/pipeline_processor.py",
        "src/monitoring/pipeline_monitor.py",
        "src/utils/helpers.py"
    ]
    
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} missing")
            return False
    
    return True

def main():
    """Run all basic tests."""
    print("🚀 Starting Zeko AI Pipeline Intelligence System Tests")
    print("=" * 60)
    
    tests = [
        ("Directory Structure", test_directory_structure),
        ("File Structure", test_file_structure),
        ("Module Imports", test_imports),
        ("Helper Functions", test_helpers),
        ("Configuration", test_config)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name} test...")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} test passed!")
            else:
                print(f"❌ {test_name} test failed!")
        except Exception as e:
            print(f"❌ {test_name} test failed with error: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! System is ready for use.")
        print("\n📝 Next steps:")
        print("   1. Install dependencies: pip install -r requirements.txt")
        print("   2. Set up Neo4j database")
        print("   3. Configure OpenAI API key")
        print("   4. Run: python main.py --test")
        return True
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 