"""
Learning Engine for the Intelligence Loop

This module implements:
- Pattern discovery and learning from data
- Knowledge representation and storage
- Continuous improvement mechanisms
- Explainable learning insights
- Local knowledge persistence
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import json
import pickle
import logging
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import re

# Define LearningInsight locally to avoid circular import
@dataclass
class LearningInsight:
    """Represents a learning insight or pattern discovered by the system."""
    pattern: str
    confidence: float
    evidence: List[str]
    timestamp: datetime
    source: str


@dataclass
class KnowledgePattern:
    """Represents a learned pattern in the system."""
    pattern_id: str
    pattern_type: str
    features: Dict[str, Any]
    confidence: float
    frequency: int
    first_seen: datetime
    last_seen: datetime
    examples: List[str]
    metadata: Dict[str, Any]


class LearningEngine:
    """
    Implements the core learning mechanism for the intelligence loop.
    
    The learning engine:
    - Discovers patterns in processed data
    - Builds knowledge representations
    - Tracks learning progress over time
    - Provides explainable insights
    - Stores all learning locally
    """
    
    def __init__(self, storage_dir: Path):
        """
        Initialize the learning engine.
        
        Args:
            storage_dir: Directory to store learning data and insights
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger(__name__)
        
        # Learning state
        self.patterns: Dict[str, KnowledgePattern] = {}
        self.feature_history: List[Dict[str, Any]] = []
        self.learning_cycles = 0
        self.last_learning_time: Optional[datetime] = None
        
        # Pattern discovery parameters
        self.similarity_threshold = 0.7
        self.min_pattern_frequency = 2
        self.max_patterns = 100
        
        # Clustering for pattern discovery
        self.kmeans = KMeans(n_clusters=5, random_state=42)
        
        self.logger.info("Learning Engine initialized")
    
    def learn(self, processed_data: Dict[str, Any]) -> List[LearningInsight]:
        """
        Learn patterns from processed data.
        
        Args:
            processed_data: Output from data processor
            
        Returns:
            List of new learning insights discovered
        """
        self.logger.info("Starting learning cycle")
        
        try:
            # Extract features for learning
            features = processed_data.get("features", {})
            metadata = processed_data.get("metadata", {})
            
            # Store feature history
            self.feature_history.append({
                "features": features,
                "metadata": metadata,
                "timestamp": datetime.now()
            })
            
            # Discover new patterns
            new_patterns = self._discover_patterns(features, metadata)
            
            # Update existing patterns
            updated_patterns = self._update_patterns(features, metadata)
            
            # Generate insights
            insights = self._generate_insights(new_patterns, updated_patterns)
            
            # Update learning state
            self.learning_cycles += 1
            self.last_learning_time = datetime.now()
            
            # Save learning state
            self._save_learning_state()
            
            self.logger.info(f"Learning cycle completed. Found {len(new_patterns)} new patterns, {len(insights)} insights")
            
            return insights
            
        except Exception as e:
            self.logger.error(f"Error in learning cycle: {e}")
            raise
    
    def _discover_patterns(self, features: Dict[str, Any], metadata: Dict[str, Any]) -> List[KnowledgePattern]:
        """Discover new patterns in the data."""
        new_patterns = []
        
        # Pattern discovery strategies
        strategies = [
            self._discover_numeric_patterns,
            self._discover_text_patterns,
            self._discover_structural_patterns,
            self._discover_temporal_patterns
        ]
        
        for strategy in strategies:
            try:
                patterns = strategy(features, metadata)
                new_patterns.extend(patterns)
            except Exception as e:
                self.logger.warning(f"Pattern discovery strategy failed: {e}")
        
        # Filter and rank patterns
        valid_patterns = self._filter_patterns(new_patterns)
        
        # Add to knowledge base
        for pattern in valid_patterns:
            self.patterns[pattern.pattern_id] = pattern
        
        return valid_patterns
    
    def _discover_numeric_patterns(self, features: Dict[str, Any], metadata: Dict[str, Any]) -> List[KnowledgePattern]:
        """Discover patterns in numeric features."""
        patterns = []
        numeric_features = {}
        
        # Extract numeric features
        for key, value in features.items():
            if isinstance(value, (int, float)) and not key.startswith('tfidf'):
                numeric_features[key] = value
        
        if len(numeric_features) < 2:
            return patterns
        
        # Analyze numeric patterns
        values = list(numeric_features.values())
        
        # Range pattern
        value_range = max(values) - min(values)
        if value_range > 0:
            patterns.append(KnowledgePattern(
                pattern_id=f"numeric_range_{len(self.patterns)}",
                pattern_type="numeric_range",
                features={"range": value_range, "min": min(values), "max": max(values)},
                confidence=0.8,
                frequency=1,
                first_seen=datetime.now(),
                last_seen=datetime.now(),
                examples=[f"Numeric range: {value_range}"],
                metadata={"feature_count": len(numeric_features)}
            ))
        
        # Distribution pattern
        mean_val = np.mean(values)
        std_val = np.std(values)
        if std_val > 0:
            patterns.append(KnowledgePattern(
                pattern_id=f"numeric_distribution_{len(self.patterns)}",
                pattern_type="numeric_distribution",
                features={"mean": mean_val, "std": std_val, "cv": std_val/mean_val},
                confidence=0.7,
                frequency=1,
                first_seen=datetime.now(),
                last_seen=datetime.now(),
                examples=[f"Distribution: mean={mean_val:.2f}, std={std_val:.2f}"],
                metadata={"feature_count": len(numeric_features)}
            ))
        
        return patterns
    
    def _discover_text_patterns(self, features: Dict[str, Any], metadata: Dict[str, Any]) -> List[KnowledgePattern]:
        """Discover patterns in text features."""
        patterns = []
        
        # Text length patterns
        if "length" in features:
            length = features["length"]
            if length > 100:
                patterns.append(KnowledgePattern(
                    pattern_id=f"long_text_{len(self.patterns)}",
                    pattern_type="text_length",
                    features={"length": length, "category": "long"},
                    confidence=0.9,
                    frequency=1,
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    examples=[f"Long text: {length} characters"],
                    metadata={"threshold": 100}
                ))
            elif length < 50:
                patterns.append(KnowledgePattern(
                    pattern_id=f"short_text_{len(self.patterns)}",
                    pattern_type="text_length",
                    features={"length": length, "category": "short"},
                    confidence=0.9,
                    frequency=1,
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    examples=[f"Short text: {length} characters"],
                    metadata={"threshold": 50}
                ))
        
        # Sentiment patterns
        if "sentiment_score" in features:
            sentiment = features["sentiment_score"]
            if sentiment > 0.3:
                patterns.append(KnowledgePattern(
                    pattern_id=f"positive_sentiment_{len(self.patterns)}",
                    pattern_type="sentiment",
                    features={"sentiment": sentiment, "category": "positive"},
                    confidence=0.8,
                    frequency=1,
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    examples=[f"Positive sentiment: {sentiment:.2f}"],
                    metadata={"threshold": 0.3}
                ))
            elif sentiment < -0.3:
                patterns.append(KnowledgePattern(
                    pattern_id=f"negative_sentiment_{len(self.patterns)}",
                    pattern_type="sentiment",
                    features={"sentiment": sentiment, "category": "negative"},
                    confidence=0.8,
                    frequency=1,
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    examples=[f"Negative sentiment: {sentiment:.2f}"],
                    metadata={"threshold": -0.3}
                ))
        
        # Complexity patterns
        if "complexity_score" in features:
            complexity = features["complexity_score"]
            if complexity > 0.6:
                patterns.append(KnowledgePattern(
                    pattern_id=f"complex_text_{len(self.patterns)}",
                    pattern_type="complexity",
                    features={"complexity": complexity, "category": "complex"},
                    confidence=0.7,
                    frequency=1,
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    examples=[f"Complex text: {complexity:.2f}"],
                    metadata={"threshold": 0.6}
                ))
        
        return patterns
    
    def _discover_structural_patterns(self, features: Dict[str, Any], metadata: Dict[str, Any]) -> List[KnowledgePattern]:
        """Discover patterns in structural features."""
        patterns = []
        
        # Feature count patterns
        feature_count = len(features)
        if feature_count > 10:
            patterns.append(KnowledgePattern(
                pattern_id=f"high_feature_count_{len(self.patterns)}",
                pattern_type="feature_count",
                features={"count": feature_count, "category": "high"},
                confidence=0.8,
                frequency=1,
                first_seen=datetime.now(),
                last_seen=datetime.now(),
                examples=[f"High feature count: {feature_count}"],
                metadata={"threshold": 10}
            ))
        
        # Data type patterns
        if "data_type" in metadata:
            data_type = metadata["data_type"]
            patterns.append(KnowledgePattern(
                pattern_id=f"data_type_{data_type}_{len(self.patterns)}",
                pattern_type="data_type",
                features={"type": data_type},
                confidence=1.0,
                frequency=1,
                first_seen=datetime.now(),
                last_seen=datetime.now(),
                examples=[f"Data type: {data_type}"],
                metadata={}
            ))
        
        return patterns
    
    def _discover_temporal_patterns(self, features: Dict[str, Any], metadata: Dict[str, Any]) -> List[KnowledgePattern]:
        """Discover temporal patterns in the data."""
        patterns = []
        
        # Time-based patterns (if we have historical data)
        if len(self.feature_history) > 1:
            # Analyze frequency patterns
            recent_count = len([f for f in self.feature_history[-5:] if f["features"]])
            if recent_count > 3:
                patterns.append(KnowledgePattern(
                    pattern_id=f"high_frequency_{len(self.patterns)}",
                    pattern_type="temporal_frequency",
                    features={"recent_count": recent_count, "category": "high_frequency"},
                    confidence=0.7,
                    frequency=1,
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    examples=[f"High frequency: {recent_count} recent inputs"],
                    metadata={"window_size": 5}
                ))
        
        return patterns
    
    def _filter_patterns(self, patterns: List[KnowledgePattern]) -> List[KnowledgePattern]:
        """Filter and rank patterns based on quality criteria."""
        filtered = []
        
        for pattern in patterns:
            # Check minimum frequency
            if pattern.frequency < self.min_pattern_frequency:
                continue
            
            # Check confidence threshold
            if pattern.confidence < self.similarity_threshold:
                continue
            
            # Check if pattern is too similar to existing ones
            if not self._is_unique_pattern(pattern):
                continue
            
            filtered.append(pattern)
        
        # Sort by confidence and frequency
        filtered.sort(key=lambda p: (p.confidence, p.frequency), reverse=True)
        
        # Limit number of patterns
        return filtered[:self.max_patterns]
    
    def _is_unique_pattern(self, pattern: KnowledgePattern) -> bool:
        """Check if pattern is unique compared to existing patterns."""
        for existing in self.patterns.values():
            if (pattern.pattern_type == existing.pattern_type and
                self._calculate_similarity(pattern, existing) > 0.8):
                return False
        return True
    
    def _calculate_similarity(self, pattern1: KnowledgePattern, pattern2: KnowledgePattern) -> float:
        """Calculate similarity between two patterns."""
        # Simple similarity based on pattern type and features
        if pattern1.pattern_type != pattern2.pattern_type:
            return 0.0
        
        # Compare feature values
        common_keys = set(pattern1.features.keys()) & set(pattern2.features.keys())
        if not common_keys:
            return 0.0
        
        similarities = []
        for key in common_keys:
            val1 = pattern1.features[key]
            val2 = pattern2.features[key]
            
            if isinstance(val1, (int, float)) and isinstance(val2, (int, float)):
                # Numeric similarity
                max_val = max(abs(val1), abs(val2))
                if max_val == 0:
                    similarity = 1.0
                else:
                    similarity = 1.0 - abs(val1 - val2) / max_val
                similarities.append(similarity)
            elif isinstance(val1, str) and isinstance(val2, str):
                # String similarity
                similarity = 1.0 if val1 == val2 else 0.0
                similarities.append(similarity)
        
        return np.mean(similarities) if similarities else 0.0
    
    def _update_patterns(self, features: Dict[str, Any], metadata: Dict[str, Any]) -> List[KnowledgePattern]:
        """Update existing patterns with new data."""
        updated = []
        
        for pattern in self.patterns.values():
            # Check if new data matches this pattern
            if self._data_matches_pattern(features, metadata, pattern):
                # Update pattern
                pattern.frequency += 1
                pattern.last_seen = datetime.now()
                
                # Update confidence based on frequency
                pattern.confidence = min(1.0, pattern.confidence + 0.1)
                
                # Add example if unique
                example = self._generate_example(features, metadata, pattern)
                if example not in pattern.examples:
                    pattern.examples.append(example)
                
                updated.append(pattern)
        
        return updated
    
    def _data_matches_pattern(self, features: Dict[str, Any], metadata: Dict[str, Any], pattern: KnowledgePattern) -> bool:
        """Check if data matches a specific pattern."""
        if pattern.pattern_type == "numeric_range":
            return self._matches_numeric_range(features, pattern)
        elif pattern.pattern_type == "text_length":
            return self._matches_text_length(features, pattern)
        elif pattern.pattern_type == "sentiment":
            return self._matches_sentiment(features, pattern)
        elif pattern.pattern_type == "data_type":
            return self._matches_data_type(metadata, pattern)
        
        return False
    
    def _matches_numeric_range(self, features: Dict[str, Any], pattern: KnowledgePattern) -> bool:
        """Check if data matches numeric range pattern."""
        pattern_range = pattern.features.get("range", 0)
        pattern_min = pattern.features.get("min", 0)
        pattern_max = pattern.features.get("max", 0)
        
        # Find numeric features
        numeric_values = [v for v in features.values() if isinstance(v, (int, float))]
        if not numeric_values:
            return False
        
        data_range = max(numeric_values) - min(numeric_values)
        data_min = min(numeric_values)
        data_max = max(numeric_values)
        
        # Check if ranges are similar
        range_similarity = 1.0 - abs(data_range - pattern_range) / max(pattern_range, 1)
        return range_similarity > 0.7
    
    def _matches_text_length(self, features: Dict[str, Any], pattern: KnowledgePattern) -> bool:
        """Check if data matches text length pattern."""
        if "length" not in features:
            return False
        
        length = features["length"]
        category = pattern.features.get("category", "")
        
        if category == "long" and length > 100:
            return True
        elif category == "short" and length < 50:
            return True
        
        return False
    
    def _matches_sentiment(self, features: Dict[str, Any], pattern: KnowledgePattern) -> bool:
        """Check if data matches sentiment pattern."""
        if "sentiment_score" not in features:
            return False
        
        sentiment = features["sentiment_score"]
        category = pattern.features.get("category", "")
        
        if category == "positive" and sentiment > 0.3:
            return True
        elif category == "negative" and sentiment < -0.3:
            return True
        
        return False
    
    def _matches_data_type(self, metadata: Dict[str, Any], pattern: KnowledgePattern) -> bool:
        """Check if data matches data type pattern."""
        data_type = metadata.get("data_type", "")
        pattern_type = pattern.features.get("type", "")
        
        return data_type == pattern_type
    
    def _generate_example(self, features: Dict[str, Any], metadata: Dict[str, Any], pattern: KnowledgePattern) -> str:
        """Generate an example description for a pattern."""
        if pattern.pattern_type == "numeric_range":
            return f"Range: {features.get('length', 'N/A')}"
        elif pattern.pattern_type == "text_length":
            return f"Length: {features.get('length', 'N/A')}"
        elif pattern.pattern_type == "sentiment":
            return f"Sentiment: {features.get('sentiment_score', 'N/A'):.2f}"
        elif pattern.pattern_type == "data_type":
            return f"Type: {metadata.get('data_type', 'N/A')}"
        
        return "Example"
    
    def _generate_insights(self, new_patterns: List[KnowledgePattern], updated_patterns: List[KnowledgePattern]) -> List[LearningInsight]:
        """Generate learning insights from patterns."""
        insights = []
        
        # Insights from new patterns
        for pattern in new_patterns:
            insight = LearningInsight(
                pattern=f"Discovered {pattern.pattern_type} pattern",
                confidence=pattern.confidence,
                evidence=pattern.examples,
                timestamp=datetime.now(),
                source="pattern_discovery"
            )
            insights.append(insight)
        
        # Insights from updated patterns
        for pattern in updated_patterns:
            insight = LearningInsight(
                pattern=f"Strengthened {pattern.pattern_type} pattern (frequency: {pattern.frequency})",
                confidence=pattern.confidence,
                evidence=pattern.examples[-3:],  # Last 3 examples
                timestamp=datetime.now(),
                source="pattern_update"
            )
            insights.append(insight)
        
        # Global insights
        if len(self.patterns) > 0:
            total_patterns = len(self.patterns)
            avg_confidence = np.mean([p.confidence for p in self.patterns.values()])
            
            insight = LearningInsight(
                pattern=f"Knowledge base contains {total_patterns} patterns with {avg_confidence:.2f} average confidence",
                confidence=avg_confidence,
                evidence=[f"Total patterns: {total_patterns}", f"Average confidence: {avg_confidence:.2f}"],
                timestamp=datetime.now(),
                source="knowledge_summary"
            )
            insights.append(insight)
        
        return insights
    
    def get_all_insights(self) -> List[LearningInsight]:
        """Get all learning insights."""
        insights = []
        
        for pattern in self.patterns.values():
            insight = LearningInsight(
                pattern=f"{pattern.pattern_type} pattern (confidence: {pattern.confidence:.2f})",
                confidence=pattern.confidence,
                evidence=pattern.examples,
                timestamp=pattern.last_seen,
                source=pattern.pattern_id
            )
            insights.append(insight)
        
        return insights
    
    def get_last_learning_time(self) -> Optional[datetime]:
        """Get the timestamp of the last learning cycle."""
        return self.last_learning_time
    
    def _save_learning_state(self) -> None:
        """Save learning state to local storage."""
        state = {
            "patterns": {pid: asdict(pattern) for pid, pattern in self.patterns.items()},
            "learning_cycles": self.learning_cycles,
            "last_learning_time": self.last_learning_time.isoformat() if self.last_learning_time else None
        }
        
        state_file = self.storage_dir / "learning_state.json"
        with open(state_file, 'w') as f:
            json.dump(state, f, indent=2, default=str)
        
        self.logger.debug(f"Learning state saved to {state_file}")
    
    def load_state(self) -> None:
        """Load learning state from local storage."""
        state_file = self.storage_dir / "learning_state.json"
        
        if not state_file.exists():
            self.logger.info("No previous learning state found")
            return
        
        try:
            with open(state_file, 'r') as f:
                state = json.load(f)
            
            # Load patterns
            self.patterns = {}
            for pid, pattern_data in state.get("patterns", {}).items():
                # Convert timestamp strings back to datetime
                pattern_data["first_seen"] = datetime.fromisoformat(pattern_data["first_seen"])
                pattern_data["last_seen"] = datetime.fromisoformat(pattern_data["last_seen"])
                
                self.patterns[pid] = KnowledgePattern(**pattern_data)
            
            # Load other state
            self.learning_cycles = state.get("learning_cycles", 0)
            last_time = state.get("last_learning_time")
            self.last_learning_time = datetime.fromisoformat(last_time) if last_time else None
            
            self.logger.info(f"Loaded {len(self.patterns)} patterns from previous state")
            
        except Exception as e:
            self.logger.error(f"Error loading learning state: {e}")
    
    def save_state(self) -> None:
        """Save current learning state."""
        self._save_learning_state() 