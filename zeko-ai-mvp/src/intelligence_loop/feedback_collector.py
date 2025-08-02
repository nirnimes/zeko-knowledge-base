"""
Feedback Collector for the Intelligence Loop

This module implements:
- Collection and storage of user feedback
- Feedback analysis and categorization
- Learning improvement suggestions
- Feedback history tracking
- Quality metrics calculation
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import json
import logging
from pathlib import Path
import numpy as np
from collections import defaultdict, Counter
import re

# Define Decision locally to avoid circular import
@dataclass
class Decision:
    """Represents a decision made by the intelligence system."""
    action: str
    confidence: float
    reasoning: str
    alternatives: List[str]
    timestamp: datetime
    context: Dict[str, Any]


@dataclass
class FeedbackEntry:
    """Represents a single feedback entry."""
    feedback_id: str
    decision: Decision
    feedback_text: str
    rating: float
    category: str
    timestamp: datetime
    metadata: Dict[str, Any]


class FeedbackCollector:
    """
    Collects and processes feedback to improve the learning system.
    
    The feedback collector:
    - Stores feedback with associated decisions
    - Analyzes feedback patterns and trends
    - Provides insights for system improvement
    - Tracks feedback quality and consistency
    - Suggests learning improvements
    """
    
    def __init__(self, storage_dir: Path):
        """
        Initialize the feedback collector.
        
        Args:
            storage_dir: Directory to store feedback data
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger(__name__)
        
        # Feedback state
        self.feedback_entries: List[FeedbackEntry] = []
        self.feedback_stats: Dict[str, Any] = defaultdict(int)
        self.quality_metrics: Dict[str, float] = {}
        
        # Feedback analysis parameters
        self.rating_thresholds = {
            "excellent": 0.9,
            "good": 0.7,
            "acceptable": 0.5,
            "poor": 0.3,
            "unacceptable": 0.0
        }
        
        self.logger.info("Feedback Collector initialized")
    
    def collect(self, decision: Decision, feedback_text: str, rating: float) -> None:
        """
        Collect feedback for a decision.
        
        Args:
            decision: The decision that was made
            feedback_text: Text feedback from user
            rating: Numerical rating (0.0 to 1.0)
        """
        self.logger.info(f"Collecting feedback: {feedback_text} (rating: {rating})")
        
        try:
            # Validate rating
            rating = max(0.0, min(1.0, rating))
            
            # Categorize feedback
            category = self._categorize_feedback(feedback_text, rating)
            
            # Create feedback entry
            feedback_id = f"feedback_{len(self.feedback_entries)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            entry = FeedbackEntry(
                feedback_id=feedback_id,
                decision=decision,
                feedback_text=feedback_text,
                rating=rating,
                category=category,
                timestamp=datetime.now(),
                metadata=self._extract_metadata(feedback_text, rating)
            )
            
            # Store feedback
            self.feedback_entries.append(entry)
            self._update_stats(entry)
            
            # Save feedback
            self._save_feedback(entry)
            
            self.logger.info(f"Feedback collected and categorized as: {category}")
            
        except Exception as e:
            self.logger.error(f"Error collecting feedback: {e}")
            raise
    
    def _categorize_feedback(self, feedback_text: str, rating: float) -> str:
        """Categorize feedback based on text content and rating."""
        # Determine quality category based on rating
        if rating >= self.rating_thresholds["excellent"]:
            quality = "excellent"
        elif rating >= self.rating_thresholds["good"]:
            quality = "good"
        elif rating >= self.rating_thresholds["acceptable"]:
            quality = "acceptable"
        elif rating >= self.rating_thresholds["poor"]:
            quality = "poor"
        else:
            quality = "unacceptable"
        
        # Analyze text content for additional categorization
        text_lower = feedback_text.lower()
        
        if any(word in text_lower for word in ["great", "excellent", "perfect", "amazing"]):
            sentiment = "positive"
        elif any(word in text_lower for word in ["bad", "terrible", "awful", "wrong"]):
            sentiment = "negative"
        elif any(word in text_lower for word in ["okay", "fine", "acceptable"]):
            sentiment = "neutral"
        else:
            sentiment = "mixed"
        
        # Determine feedback type
        if any(word in text_lower for word in ["accuracy", "correct", "wrong", "mistake"]):
            feedback_type = "accuracy"
        elif any(word in text_lower for word in ["speed", "fast", "slow", "time"]):
            feedback_type = "performance"
        elif any(word in text_lower for word in ["explanation", "reasoning", "understand"]):
            feedback_type = "explainability"
        elif any(word in text_lower for word in ["useful", "helpful", "value"]):
            feedback_type = "utility"
        else:
            feedback_type = "general"
        
        return f"{quality}_{sentiment}_{feedback_type}"
    
    def _extract_metadata(self, feedback_text: str, rating: float) -> Dict[str, Any]:
        """Extract metadata from feedback."""
        metadata = {
            "text_length": len(feedback_text),
            "word_count": len(feedback_text.split()),
            "has_question": "?" in feedback_text,
            "has_exclamation": "!" in feedback_text,
            "rating_category": self._get_rating_category(rating),
            "sentiment_score": self._calculate_sentiment(feedback_text)
        }
        
        # Extract keywords
        keywords = self._extract_keywords(feedback_text)
        metadata["keywords"] = keywords
        
        # Extract suggestions
        suggestions = self._extract_suggestions(feedback_text)
        metadata["suggestions"] = suggestions
        
        return metadata
    
    def _get_rating_category(self, rating: float) -> str:
        """Get rating category based on thresholds."""
        for category, threshold in self.rating_thresholds.items():
            if rating >= threshold:
                return category
        return "unacceptable"
    
    def _calculate_sentiment(self, text: str) -> float:
        """Calculate sentiment score for feedback text."""
        positive_words = {'good', 'great', 'excellent', 'amazing', 'wonderful', 'love', 'like', 'happy', 'perfect'}
        negative_words = {'bad', 'terrible', 'awful', 'hate', 'dislike', 'sad', 'angry', 'frustrated', 'wrong'}
        
        words = text.lower().split()
        positive_count = sum(1 for word in words if word in positive_words)
        negative_count = sum(1 for word in words if word in negative_words)
        
        total_words = len(words)
        if total_words == 0:
            return 0.0
        
        return (positive_count - negative_count) / total_words
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from feedback text."""
        # Simple keyword extraction
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        word_freq = Counter(words)
        
        # Filter out common words
        common_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        keywords = [word for word, freq in word_freq.most_common(10) if word not in common_words]
        
        return keywords[:5]  # Return top 5 keywords
    
    def _extract_suggestions(self, text: str) -> List[str]:
        """Extract suggestions from feedback text."""
        suggestions = []
        
        # Look for suggestion patterns
        suggestion_patterns = [
            r'should\s+(\w+)',
            r'could\s+(\w+)',
            r'might\s+(\w+)',
            r'would\s+(\w+)',
            r'need\s+to\s+(\w+)',
            r'want\s+to\s+(\w+)'
        ]
        
        for pattern in suggestion_patterns:
            matches = re.findall(pattern, text.lower())
            suggestions.extend(matches)
        
        return list(set(suggestions))  # Remove duplicates
    
    def _update_stats(self, entry: FeedbackEntry) -> None:
        """Update feedback statistics."""
        # Update category counts
        self.feedback_stats[f"category_{entry.category}"] += 1
        
        # Update rating statistics
        self.feedback_stats["total_feedback"] += 1
        self.feedback_stats["total_rating"] += entry.rating
        
        # Update quality metrics
        if entry.rating >= 0.7:
            self.feedback_stats["positive_feedback"] += 1
        elif entry.rating <= 0.3:
            self.feedback_stats["negative_feedback"] += 1
        else:
            self.feedback_stats["neutral_feedback"] += 1
    
    def _save_feedback(self, entry: FeedbackEntry) -> None:
        """Save feedback entry to local storage."""
        feedback_file = self.storage_dir / f"feedback_{entry.feedback_id}.json"
        
        # Convert to JSON-serializable format
        feedback_data = {
            "feedback_id": entry.feedback_id,
            "decision": {
                "action": entry.decision.action,
                "confidence": entry.decision.confidence,
                "reasoning": entry.decision.reasoning,
                "timestamp": entry.decision.timestamp.isoformat()
            },
            "feedback_text": entry.feedback_text,
            "rating": entry.rating,
            "category": entry.category,
            "timestamp": entry.timestamp.isoformat(),
            "metadata": entry.metadata
        }
        
        with open(feedback_file, 'w') as f:
            json.dump(feedback_data, f, indent=2)
        
        self.logger.debug(f"Feedback saved to {feedback_file}")
    
    def get_feedback_summary(self) -> Dict[str, Any]:
        """Get a summary of collected feedback."""
        if not self.feedback_entries:
            return {
                "total_feedback": 0,
                "average_rating": 0.0,
                "categories": {},
                "recent_feedback": []
            }
        
        # Calculate statistics
        total_feedback = len(self.feedback_entries)
        average_rating = np.mean([entry.rating for entry in self.feedback_entries])
        
        # Category distribution
        categories = Counter([entry.category for entry in self.feedback_entries])
        
        # Recent feedback
        recent_feedback = []
        for entry in self.feedback_entries[-5:]:  # Last 5 entries
            recent_feedback.append({
                "feedback_id": entry.feedback_id,
                "rating": entry.rating,
                "category": entry.category,
                "timestamp": entry.timestamp.isoformat(),
                "action": entry.decision.action
            })
        
        return {
            "total_feedback": total_feedback,
            "average_rating": average_rating,
            "categories": dict(categories),
            "recent_feedback": recent_feedback,
            "quality_distribution": {
                "excellent": self.feedback_stats.get("category_excellent_positive_general", 0),
                "good": self.feedback_stats.get("category_good_positive_general", 0),
                "acceptable": self.feedback_stats.get("category_acceptable_neutral_general", 0),
                "poor": self.feedback_stats.get("category_poor_negative_general", 0),
                "unacceptable": self.feedback_stats.get("category_unacceptable_negative_general", 0)
            }
        }
    
    def get_improvement_suggestions(self) -> List[Dict[str, Any]]:
        """Get suggestions for system improvement based on feedback."""
        suggestions = []
        
        if not self.feedback_entries:
            return suggestions
        
        # Analyze low-rated feedback for improvement areas
        low_rated_feedback = [entry for entry in self.feedback_entries if entry.rating < 0.5]
        
        if low_rated_feedback:
            # Analyze common issues
            common_keywords = Counter()
            for entry in low_rated_feedback:
                common_keywords.update(entry.metadata.get("keywords", []))
            
            # Generate suggestions based on common issues
            for keyword, count in common_keywords.most_common(3):
                if keyword in ["accuracy", "correct", "wrong"]:
                    suggestions.append({
                        "area": "decision_accuracy",
                        "suggestion": f"Improve decision accuracy based on {count} feedback entries mentioning '{keyword}'",
                        "priority": "high" if count > 2 else "medium",
                        "evidence": f"{count} feedback entries"
                    })
                elif keyword in ["speed", "fast", "slow"]:
                    suggestions.append({
                        "area": "performance",
                        "suggestion": f"Optimize system performance based on {count} feedback entries mentioning '{keyword}'",
                        "priority": "medium",
                        "evidence": f"{count} feedback entries"
                    })
                elif keyword in ["explanation", "reasoning"]:
                    suggestions.append({
                        "area": "explainability",
                        "suggestion": f"Improve decision explanations based on {count} feedback entries mentioning '{keyword}'",
                        "priority": "medium",
                        "evidence": f"{count} feedback entries"
                    })
        
        # Analyze rating trends
        recent_ratings = [entry.rating for entry in self.feedback_entries[-10:]]
        if len(recent_ratings) >= 5:
            recent_avg = np.mean(recent_ratings)
            overall_avg = np.mean([entry.rating for entry in self.feedback_entries])
            
            if recent_avg < overall_avg:
                suggestions.append({
                    "area": "trend_analysis",
                    "suggestion": "Recent feedback shows declining satisfaction. Review recent changes.",
                    "priority": "high",
                    "evidence": f"Recent average: {recent_avg:.2f}, Overall average: {overall_avg:.2f}"
                })
        
        return suggestions
    
    def get_feedback_quality_metrics(self) -> Dict[str, float]:
        """Calculate feedback quality metrics."""
        if not self.feedback_entries:
            return {}
        
        total_feedback = len(self.feedback_entries)
        positive_feedback = self.feedback_stats.get("positive_feedback", 0)
        negative_feedback = self.feedback_stats.get("negative_feedback", 0)
        
        metrics = {
            "satisfaction_rate": positive_feedback / total_feedback if total_feedback > 0 else 0.0,
            "average_rating": self.feedback_stats.get("total_rating", 0) / total_feedback if total_feedback > 0 else 0.0,
            "feedback_consistency": self._calculate_consistency(),
            "response_rate": self._calculate_response_rate()
        }
        
        return metrics
    
    def _calculate_consistency(self) -> float:
        """Calculate consistency of feedback ratings."""
        if len(self.feedback_entries) < 2:
            return 1.0
        
        ratings = [entry.rating for entry in self.feedback_entries]
        return 1.0 - np.std(ratings)  # Lower std = higher consistency
    
    def _calculate_response_rate(self) -> float:
        """Calculate feedback response rate (placeholder for future implementation)."""
        # This would typically compare feedback to total decisions
        # For now, return a placeholder value
        return 0.8  # Assume 80% response rate
    
    def load_feedback_history(self) -> None:
        """Load feedback history from local storage."""
        feedback_files = list(self.storage_dir.glob("feedback_*.json"))
        
        for feedback_file in feedback_files:
            try:
                with open(feedback_file, 'r') as f:
                    data = json.load(f)
                
                # Reconstruct Decision object
                decision = Decision(
                    action=data["decision"]["action"],
                    confidence=data["decision"]["confidence"],
                    reasoning=data["decision"]["reasoning"],
                    alternatives=[],  # Not stored in feedback
                    timestamp=datetime.fromisoformat(data["decision"]["timestamp"]),
                    context={}  # Not stored in feedback
                )
                
                # Create FeedbackEntry
                entry = FeedbackEntry(
                    feedback_id=data["feedback_id"],
                    decision=decision,
                    feedback_text=data["feedback_text"],
                    rating=data["rating"],
                    category=data["category"],
                    timestamp=datetime.fromisoformat(data["timestamp"]),
                    metadata=data["metadata"]
                )
                
                self.feedback_entries.append(entry)
                self._update_stats(entry)
                
            except Exception as e:
                self.logger.warning(f"Error loading feedback from {feedback_file}: {e}")
        
        self.logger.info(f"Loaded {len(self.feedback_entries)} feedback entries from history")
    
    def save_feedback_summary(self) -> None:
        """Save feedback summary to local storage."""
        summary = {
            "feedback_summary": self.get_feedback_summary(),
            "quality_metrics": self.get_feedback_quality_metrics(),
            "improvement_suggestions": self.get_improvement_suggestions(),
            "timestamp": datetime.now().isoformat()
        }
        
        summary_file = self.storage_dir / "feedback_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        self.logger.debug(f"Feedback summary saved to {summary_file}") 