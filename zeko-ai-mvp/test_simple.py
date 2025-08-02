#!/usr/bin/env python3
"""
Simple test script for the Zeko AI Self-Learning Intelligence Loop MVP

This script tests the basic functionality of all components to ensure
everything is working correctly.
"""

import sys
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_imports():
    """Test that all modules can be imported correctly."""
    print("🧪 Testing imports...")
    
    try:
        from intelligence_loop import IntelligenceLoop, create_intelligence_loop
        print("✅ Main intelligence loop imported successfully")
    except ImportError as e:
        print(f"❌ Error importing main intelligence loop: {e}")
        return False
    
    try:
        from intelligence_loop.data_processor import DataProcessor
        print("✅ Data processor imported successfully")
    except ImportError as e:
        print(f"❌ Error importing data processor: {e}")
        return False
    
    try:
        from intelligence_loop.learning_engine import LearningEngine
        print("✅ Learning engine imported successfully")
    except ImportError as e:
        print(f"❌ Error importing learning engine: {e}")
        return False
    
    try:
        from intelligence_loop.decision_maker import DecisionMaker
        print("✅ Decision maker imported successfully")
    except ImportError as e:
        print(f"❌ Error importing decision maker: {e}")
        return False
    
    try:
        from intelligence_loop.feedback_collector import FeedbackCollector
        print("✅ Feedback collector imported successfully")
    except ImportError as e:
        print(f"❌ Error importing feedback collector: {e}")
        return False
    
    return True


def test_data_processor():
    """Test the data processor component."""
    print("\n🧪 Testing data processor...")
    
    try:
        from intelligence_loop.data_processor import DataProcessor
        from pathlib import Path
        
        # Create a temporary storage directory
        storage_dir = Path("test_data_processor")
        storage_dir.mkdir(exist_ok=True)
        
        processor = DataProcessor(storage_dir)
        
        # Test text processing
        text_data = "This is a test message for processing."
        result = processor.process(text_data)
        
        if "features" in result and "metadata" in result:
            print("✅ Text processing works correctly")
        else:
            print("❌ Text processing failed")
            return False
        
        # Test structured data processing
        structured_data = {"name": "test", "value": 42}
        result = processor.process(structured_data)
        
        if "features" in result and "metadata" in result:
            print("✅ Structured data processing works correctly")
        else:
            print("❌ Structured data processing failed")
            return False
        
        # Clean up
        import shutil
        shutil.rmtree(storage_dir)
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing data processor: {e}")
        return False


def test_learning_engine():
    """Test the learning engine component."""
    print("\n🧪 Testing learning engine...")
    
    try:
        from intelligence_loop.learning_engine import LearningEngine
        from pathlib import Path
        
        # Create a temporary storage directory
        storage_dir = Path("test_learning_engine")
        storage_dir.mkdir(exist_ok=True)
        
        engine = LearningEngine(storage_dir)
        
        # Test learning with sample data
        processed_data = {
            "features": {
                "length": 50,
                "sentiment_score": 0.5,
                "complexity_score": 0.3
            },
            "metadata": {
                "data_type": "text",
                "source": "test"
            }
        }
        
        insights = engine.learn(processed_data)
        
        if isinstance(insights, list):
            print("✅ Learning engine works correctly")
        else:
            print("❌ Learning engine failed")
            return False
        
        # Clean up
        import shutil
        shutil.rmtree(storage_dir)
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing learning engine: {e}")
        return False


def test_decision_maker():
    """Test the decision maker component."""
    print("\n🧪 Testing decision maker...")
    
    try:
        from intelligence_loop.decision_maker import DecisionMaker
        from pathlib import Path
        
        # Create a temporary storage directory
        storage_dir = Path("test_decision_maker")
        storage_dir.mkdir(exist_ok=True)
        
        maker = DecisionMaker(storage_dir)
        
        # Test decision making
        context = {
            "text": "test message",
            "length": 12,
            "sentiment": 0.5
        }
        
        decision = maker.decide(context)
        
        if hasattr(decision, 'action') and hasattr(decision, 'confidence'):
            print("✅ Decision maker works correctly")
        else:
            print("❌ Decision maker failed")
            return False
        
        # Clean up
        import shutil
        shutil.rmtree(storage_dir)
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing decision maker: {e}")
        return False


def test_feedback_collector():
    """Test the feedback collector component."""
    print("\n🧪 Testing feedback collector...")
    
    try:
        from intelligence_loop.feedback_collector import FeedbackCollector
        from intelligence_loop import Decision
        from pathlib import Path
        from datetime import datetime
        
        # Create a temporary storage directory
        storage_dir = Path("test_feedback_collector")
        storage_dir.mkdir(exist_ok=True)
        
        collector = FeedbackCollector(storage_dir)
        
        # Create a test decision
        decision = Decision(
            action="test_action",
            confidence=0.8,
            reasoning="Test reasoning",
            alternatives=["alt1", "alt2"],
            timestamp=datetime.now(),
            context={"test": "data"}
        )
        
        # Test feedback collection
        collector.collect(decision, "Great decision!", 0.9)
        
        summary = collector.get_feedback_summary()
        
        if summary["total_feedback"] > 0:
            print("✅ Feedback collector works correctly")
        else:
            print("❌ Feedback collector failed")
            return False
        
        # Clean up
        import shutil
        shutil.rmtree(storage_dir)
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing feedback collector: {e}")
        return False


def test_full_loop():
    """Test the complete intelligence loop."""
    print("\n🧪 Testing complete intelligence loop...")
    
    try:
        from intelligence_loop import create_intelligence_loop
        
        # Create the intelligence loop
        loop = create_intelligence_loop("test_full_loop")
        
        # Start the loop
        loop.start()
        
        # Test processing input
        input_data = "This is a test message for the intelligence loop."
        processed_data = loop.process_input(input_data)
        
        if "features" in processed_data:
            print("✅ Input processing works")
        else:
            print("❌ Input processing failed")
            return False
        
        # Test learning
        insights = loop.learn_from_data(processed_data)
        
        if isinstance(insights, list):
            print("✅ Learning works")
        else:
            print("❌ Learning failed")
            return False
        
        # Test decision making
        context = {"text": input_data, "length": len(input_data)}
        decision = loop.make_decision(context)
        
        if hasattr(decision, 'action'):
            print("✅ Decision making works")
        else:
            print("❌ Decision making failed")
            return False
        
        # Test feedback collection
        loop.collect_feedback(decision, "Great test!", 0.8)
        
        # Get progress
        progress = loop.get_learning_progress()
        
        if progress["learning_cycles"] > 0:
            print("✅ Learning progress tracking works")
        else:
            print("❌ Learning progress tracking failed")
            return False
        
        # Stop the loop
        loop.stop()
        
        # Clean up
        import shutil
        shutil.rmtree(Path("test_full_loop"))
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing full loop: {e}")
        return False


def main():
    """Run all tests."""
    print("🚀 Zeko AI Self-Learning Intelligence Loop MVP - Test Suite")
    print("="*60)
    
    tests = [
        ("Import Tests", test_imports),
        ("Data Processor", test_data_processor),
        ("Learning Engine", test_learning_engine),
        ("Decision Maker", test_decision_maker),
        ("Feedback Collector", test_feedback_collector),
        ("Full Intelligence Loop", test_full_loop)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n--- Running {test_name} ---")
        if test_func():
            passed += 1
            print(f"✅ {test_name} PASSED")
        else:
            print(f"❌ {test_name} FAILED")
    
    print("\n" + "="*60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! The intelligence loop is working correctly.")
        print("\nYou can now run the full demo with:")
        print("python run_mvp.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nMake sure you have installed all dependencies:")
        print("pip install -r requirements.txt")
    
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 