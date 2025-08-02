"""
Zeko AI Self-Learning Intelligence Loop

This module implements a self-learning intelligence loop that can:
- Process input data and extract patterns
- Learn from feedback and improve over time
- Make decisions based on learned knowledge
- Provide transparent explanations for decisions
- Store all learning progress locally

The system runs completely locally without external dependencies.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import logging
import json
import os
from pathlib import Path

from .data_processor import DataProcessor
from .learning_engine import LearningEngine
from .decision_maker import DecisionMaker
from .feedback_collector import FeedbackCollector


@dataclass
class LearningInsight:
    """Represents a learning insight or pattern discovered by the system."""
    pattern: str
    confidence: float
    evidence: List[str]
    timestamp: datetime
    source: str


@dataclass
class Decision:
    """Represents a decision made by the intelligence system."""
    action: str
    confidence: float
    reasoning: str
    alternatives: List[str]
    timestamp: datetime
    context: Dict[str, Any]


class IntelligenceLoop:
    """
    Main intelligence loop that orchestrates data processing, learning, and decision making.
    
    This system implements a self-learning loop that:
    1. Processes input data to extract features and patterns
    2. Learns from the data and previous feedback
    3. Makes decisions based on learned knowledge
    4. Collects feedback to improve future decisions
    5. Stores all learning progress locally
    """
    
    def __init__(self, data_dir: str = "data/local_memory"):
        """
        Initialize the intelligence loop.
        
        Args:
            data_dir: Directory to store local data and learning progress
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize components
        self.data_processor = DataProcessor(self.data_dir / "processed")
        self.learning_engine = LearningEngine(self.data_dir / "learning")
        self.decision_maker = DecisionMaker(self.data_dir / "decisions")
        self.feedback_collector = FeedbackCollector(self.data_dir / "feedback")
        
        # Setup logging
        self.logger = logging.getLogger(__name__)
        self._setup_logging()
        
        # Learning state
        self.learning_cycle = 0
        self.total_decisions = 0
        self.successful_decisions = 0
        
        self.logger.info("Intelligence Loop initialized successfully")
    
    def _setup_logging(self):
        """Setup comprehensive logging for the intelligence loop."""
        log_file = self.data_dir / "intelligence_loop.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    
    def process_input(self, input_data: Any) -> Dict[str, Any]:
        """
        Process input data and extract features for learning.
        
        Args:
            input_data: Raw input data (text, structured data, etc.)
            
        Returns:
            Processed features and metadata
        """
        self.logger.info(f"Processing input data: {type(input_data).__name__}")
        
        try:
            processed_data = self.data_processor.process(input_data)
            self.logger.info(f"Successfully processed input with {len(processed_data['features'])} features")
            return processed_data
        except Exception as e:
            self.logger.error(f"Error processing input: {e}")
            raise
    
    def learn_from_data(self, processed_data: Dict[str, Any]) -> List[LearningInsight]:
        """
        Learn patterns from processed data.
        
        Args:
            processed_data: Output from data processor
            
        Returns:
            List of learning insights discovered
        """
        self.logger.info("Starting learning cycle")
        
        try:
            insights = self.learning_engine.learn(processed_data)
            self.learning_cycle += 1
            
            self.logger.info(f"Learning cycle {self.learning_cycle} completed with {len(insights)} insights")
            return insights
        except Exception as e:
            self.logger.error(f"Error in learning cycle: {e}")
            raise
    
    def make_decision(self, context: Dict[str, Any]) -> Decision:
        """
        Make a decision based on learned knowledge and current context.
        
        Args:
            context: Current context and input for decision making
            
        Returns:
            Decision with action, confidence, and reasoning
        """
        self.logger.info("Making decision based on learned knowledge")
        
        try:
            decision = self.decision_maker.decide(context)
            self.total_decisions += 1
            
            self.logger.info(f"Decision made: {decision.action} (confidence: {decision.confidence:.2f})")
            return decision
        except Exception as e:
            self.logger.error(f"Error making decision: {e}")
            raise
    
    def collect_feedback(self, decision: Decision, feedback: str, rating: float) -> None:
        """
        Collect feedback on a decision to improve future learning.
        
        Args:
            decision: The decision that was made
            feedback: Text feedback from user
            rating: Numerical rating (0.0 to 1.0)
        """
        self.logger.info(f"Collecting feedback: {feedback} (rating: {rating})")
        
        try:
            self.feedback_collector.collect(decision, feedback, rating)
            
            if rating > 0.7:  # Consider successful if rating > 70%
                self.successful_decisions += 1
            
            self.logger.info(f"Feedback collected. Success rate: {self.successful_decisions}/{self.total_decisions}")
        except Exception as e:
            self.logger.error(f"Error collecting feedback: {e}")
            raise
    
    def get_learning_progress(self) -> Dict[str, Any]:
        """
        Get current learning progress and statistics.
        
        Returns:
            Dictionary with learning statistics and insights
        """
        return {
            "learning_cycles": self.learning_cycle,
            "total_decisions": self.total_decisions,
            "successful_decisions": self.successful_decisions,
            "success_rate": self.successful_decisions / max(self.total_decisions, 1),
            "insights_count": len(self.learning_engine.get_all_insights()),
            "last_learning_cycle": self.learning_engine.get_last_learning_time()
        }
    
    def show_insights(self) -> None:
        """Display current learning insights in a readable format."""
        insights = self.learning_engine.get_all_insights()
        
        print(f"\n🧠 Learning Insights ({len(insights)} total):")
        print("=" * 50)
        
        for i, insight in enumerate(insights[-5:], 1):  # Show last 5 insights
            print(f"{i}. Pattern: {insight.pattern}")
            print(f"   Confidence: {insight.confidence:.2f}")
            print(f"   Evidence: {', '.join(insight.evidence[:3])}")
            print(f"   Source: {insight.source}")
            print(f"   Time: {insight.timestamp.strftime('%Y-%m-%d %H:%M')}")
            print()
    
    def start(self) -> None:
        """Start the intelligence loop and initialize learning."""
        self.logger.info("Starting Intelligence Loop")
        
        # Load any existing learning state
        self.learning_engine.load_state()
        self.decision_maker.load_state()
        
        self.logger.info("Intelligence Loop started successfully")
    
    def stop(self) -> None:
        """Stop the intelligence loop and save current state."""
        self.logger.info("Stopping Intelligence Loop")
        
        # Save current learning state
        self.learning_engine.save_state()
        self.decision_maker.save_state()
        
        self.logger.info("Intelligence Loop stopped and state saved")


# Convenience function for quick setup
def create_intelligence_loop(data_dir: str = "data/local_memory") -> IntelligenceLoop:
    """
    Create and configure an intelligence loop instance.
    
    Args:
        data_dir: Directory for storing local data
        
    Returns:
        Configured IntelligenceLoop instance
    """
    return IntelligenceLoop(data_dir) 