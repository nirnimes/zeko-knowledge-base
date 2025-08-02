"""
Data Processor for the Intelligence Loop

This module handles:
- Processing various input data formats
- Feature extraction and normalization
- Data validation and cleaning
- Local storage of processed data
- Metadata extraction for learning
"""

from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from datetime import datetime
import json
import pickle
import logging
from pathlib import Path
import re
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler


@dataclass
class ProcessedData:
    """Represents processed data with features and metadata."""
    features: Dict[str, Any]
    metadata: Dict[str, Any]
    timestamp: datetime
    data_type: str
    source: str


class DataProcessor:
    """
    Processes input data and extracts features for the learning engine.
    
    Supports various input formats:
    - Text data (documents, queries, feedback)
    - Structured data (JSON, dictionaries)
    - Numerical data (arrays, lists)
    - Mixed data types
    """
    
    def __init__(self, storage_dir: Path):
        """
        Initialize the data processor.
        
        Args:
            storage_dir: Directory to store processed data
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger(__name__)
        
        # Initialize feature extractors
        self.text_vectorizer = TfidfVectorizer(
            max_features=100,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.scaler = StandardScaler()
        
        # Data processing statistics
        self.processed_count = 0
        self.feature_types = Counter()
        
        self.logger.info("Data Processor initialized")
    
    def process(self, input_data: Any) -> Dict[str, Any]:
        """
        Process input data and extract features.
        
        Args:
            input_data: Raw input data of any type
            
        Returns:
            Dictionary with processed features and metadata
        """
        self.logger.info(f"Processing input data of type: {type(input_data).__name__}")
        
        try:
            # Determine data type and process accordingly
            if isinstance(input_data, str):
                processed = self._process_text(input_data)
            elif isinstance(input_data, dict):
                processed = self._process_dict(input_data)
            elif isinstance(input_data, (list, tuple)):
                processed = self._process_list(input_data)
            elif isinstance(input_data, (int, float)):
                processed = self._process_numeric(input_data)
            else:
                processed = self._process_generic(input_data)
            
            # Store processed data
            self._store_processed_data(processed)
            
            self.processed_count += 1
            self.feature_types[processed.data_type] += 1
            
            self.logger.info(f"Successfully processed {processed.data_type} data with {len(processed.features)} features")
            
            return {
                "features": processed.features,
                "metadata": processed.metadata,
                "timestamp": processed.timestamp.isoformat(),
                "data_type": processed.data_type,
                "source": processed.source
            }
            
        except Exception as e:
            self.logger.error(f"Error processing data: {e}")
            raise
    
    def _process_text(self, text: str) -> ProcessedData:
        """Process text data and extract features."""
        # Basic text cleaning
        cleaned_text = self._clean_text(text)
        
        # Extract text features
        features = {
            "length": len(text),
            "word_count": len(text.split()),
            "avg_word_length": np.mean([len(word) for word in text.split()]) if text.split() else 0,
            "unique_words": len(set(text.lower().split())),
            "sentiment_score": self._calculate_sentiment(text),
            "complexity_score": self._calculate_complexity(text),
            "topic_keywords": self._extract_keywords(text)
        }
        
        # TF-IDF features (if we have enough text)
        if len(text.split()) > 5:
            try:
                tfidf_features = self.text_vectorizer.fit_transform([text]).toarray()[0]
                features["tfidf_features"] = tfidf_features.tolist()
            except Exception as e:
                self.logger.warning(f"TF-IDF extraction failed: {e}")
                features["tfidf_features"] = []
        
        metadata = {
            "original_length": len(text),
            "cleaned_length": len(cleaned_text),
            "language": self._detect_language(text),
            "has_numbers": bool(re.search(r'\d', text)),
            "has_special_chars": bool(re.search(r'[^a-zA-Z0-9\s]', text))
        }
        
        return ProcessedData(
            features=features,
            metadata=metadata,
            timestamp=datetime.now(),
            data_type="text",
            source="text_input"
        )
    
    def _process_dict(self, data: Dict[str, Any]) -> ProcessedData:
        """Process dictionary/JSON data."""
        features = {}
        metadata = {}
        
        for key, value in data.items():
            if isinstance(value, (int, float)):
                features[f"numeric_{key}"] = value
            elif isinstance(value, str):
                # Process string values as text
                text_features = self._process_text(value).features
                for feature_key, feature_value in text_features.items():
                    features[f"{key}_{feature_key}"] = feature_value
            elif isinstance(value, (list, tuple)):
                features[f"list_{key}_length"] = len(value)
                features[f"list_{key}_type"] = type(value[0]).__name__ if value else "empty"
            elif isinstance(value, dict):
                features[f"dict_{key}_keys"] = len(value.keys())
        
        metadata = {
            "total_keys": len(data.keys()),
            "key_types": {k: type(v).__name__ for k, v in data.items()},
            "has_nested": any(isinstance(v, dict) for v in data.values())
        }
        
        return ProcessedData(
            features=features,
            metadata=metadata,
            timestamp=datetime.now(),
            data_type="structured",
            source="dict_input"
        )
    
    def _process_list(self, data: List[Any]) -> ProcessedData:
        """Process list/array data."""
        features = {
            "length": len(data),
            "types": [type(item).__name__ for item in data],
            "unique_types": len(set(type(item).__name__ for item in data))
        }
        
        # Process numeric lists
        if all(isinstance(item, (int, float)) for item in data):
            numeric_data = np.array(data)
            features.update({
                "mean": float(np.mean(numeric_data)),
                "std": float(np.std(numeric_data)),
                "min": float(np.min(numeric_data)),
                "max": float(np.max(numeric_data)),
                "median": float(np.median(numeric_data))
            })
        
        # Process text lists
        elif all(isinstance(item, str) for item in data):
            combined_text = " ".join(data)
            text_features = self._process_text(combined_text).features
            features.update(text_features)
        
        metadata = {
            "homogeneous": len(set(type(item).__name__ for item in data)) == 1,
            "empty": len(data) == 0
        }
        
        return ProcessedData(
            features=features,
            metadata=metadata,
            timestamp=datetime.now(),
            data_type="list",
            source="list_input"
        )
    
    def _process_numeric(self, data: Union[int, float]) -> ProcessedData:
        """Process numeric data."""
        features = {
            "value": data,
            "is_integer": isinstance(data, int),
            "magnitude": abs(data),
            "sign": np.sign(data)
        }
        
        metadata = {
            "type": type(data).__name__,
            "range": "positive" if data > 0 else "negative" if data < 0 else "zero"
        }
        
        return ProcessedData(
            features=features,
            metadata=metadata,
            timestamp=datetime.now(),
            data_type="numeric",
            source="numeric_input"
        )
    
    def _process_generic(self, data: Any) -> ProcessedData:
        """Process generic/unknown data types."""
        features = {
            "type": type(data).__name__,
            "has_attr_len": hasattr(data, '__len__'),
            "has_attr_iter": hasattr(data, '__iter__'),
            "str_representation": str(data)[:100]  # Truncate long strings
        }
        
        if hasattr(data, '__len__'):
            features["length"] = len(data)
        
        metadata = {
            "module": type(data).__module__,
            "bases": [base.__name__ for base in type(data).__bases__]
        }
        
        return ProcessedData(
            features=features,
            metadata=metadata,
            timestamp=datetime.now(),
            data_type="generic",
            source="generic_input"
        )
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove special characters (keep basic punctuation)
        text = re.sub(r'[^a-zA-Z0-9\s.,!?;:]', '', text)
        
        return text
    
    def _calculate_sentiment(self, text: str) -> float:
        """Calculate a simple sentiment score."""
        positive_words = {'good', 'great', 'excellent', 'amazing', 'wonderful', 'love', 'like', 'happy'}
        negative_words = {'bad', 'terrible', 'awful', 'hate', 'dislike', 'sad', 'angry', 'frustrated'}
        
        words = text.lower().split()
        positive_count = sum(1 for word in words if word in positive_words)
        negative_count = sum(1 for word in words if word in negative_words)
        
        total_words = len(words)
        if total_words == 0:
            return 0.0
        
        return (positive_count - negative_count) / total_words
    
    def _calculate_complexity(self, text: str) -> float:
        """Calculate text complexity score."""
        words = text.split()
        if not words:
            return 0.0
        
        # Average word length
        avg_word_length = np.mean([len(word) for word in words])
        
        # Unique word ratio
        unique_ratio = len(set(words)) / len(words)
        
        # Sentence complexity (periods, commas, etc.)
        punctuation_count = len(re.findall(r'[.,!?;:]', text))
        sentence_complexity = punctuation_count / max(len(words), 1)
        
        return (avg_word_length + unique_ratio + sentence_complexity) / 3
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract potential keywords from text."""
        # Simple keyword extraction based on frequency
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        word_freq = Counter(words)
        
        # Return top 5 most frequent words
        return [word for word, _ in word_freq.most_common(5)]
    
    def _detect_language(self, text: str) -> str:
        """Simple language detection (basic implementation)."""
        # This is a very basic implementation
        # In a real system, you'd use a proper language detection library
        
        # Check for common English patterns
        english_patterns = ['the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for']
        english_count = sum(1 for pattern in english_patterns if pattern in text.lower())
        
        if english_count > 2:
            return "english"
        else:
            return "unknown"
    
    def _store_processed_data(self, processed_data: ProcessedData) -> None:
        """Store processed data locally."""
        timestamp_str = processed_data.timestamp.strftime("%Y%m%d_%H%M%S")
        filename = f"processed_{processed_data.data_type}_{timestamp_str}.json"
        filepath = self.storage_dir / filename
        
        # Convert to JSON-serializable format
        data_to_store = {
            "features": processed_data.features,
            "metadata": processed_data.metadata,
            "timestamp": processed_data.timestamp.isoformat(),
            "data_type": processed_data.data_type,
            "source": processed_data.source
        }
        
        with open(filepath, 'w') as f:
            json.dump(data_to_store, f, indent=2)
        
        self.logger.debug(f"Stored processed data to {filepath}")
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing statistics."""
        return {
            "total_processed": self.processed_count,
            "feature_types": dict(self.feature_types),
            "storage_location": str(self.storage_dir)
        } 