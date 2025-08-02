"""
Decision Maker for the Intelligence Loop

This module implements:
- Decision making based on learned patterns
- Confidence scoring and reasoning
- Alternative action generation
- Transparent decision explanations
- Decision history tracking
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import json
import logging
from pathlib import Path
import numpy as np
from collections import defaultdict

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
class DecisionRule:
    """Represents a decision rule based on learned patterns."""
    rule_id: str
    condition: Dict[str, Any]
    action: str
    confidence: float
    reasoning: str
    frequency: int
    success_rate: float
    created_at: datetime
    last_used: datetime


class DecisionMaker:
    """
    Makes decisions based on learned knowledge and patterns.
    
    The decision maker:
    - Analyzes current context against learned patterns
    - Generates decisions with confidence scores
    - Provides transparent reasoning for decisions
    - Tracks decision history and success rates
    - Suggests alternative actions
    """
    
    def __init__(self, storage_dir: Path):
        """
        Initialize the decision maker.
        
        Args:
            storage_dir: Directory to store decision data and history
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger(__name__)
        
        # Decision state
        self.rules: Dict[str, DecisionRule] = {}
        self.decision_history: List[Dict[str, Any]] = []
        self.total_decisions = 0
        self.successful_decisions = 0
        
        # Decision parameters
        self.min_confidence_threshold = 0.5
        self.max_alternatives = 3
        self.learning_rate = 0.1
        
        self.logger.info("Decision Maker initialized")
    
    def decide(self, context: Dict[str, Any]) -> Decision:
        """
        Make a decision based on current context and learned knowledge.
        
        Args:
            context: Current context and input for decision making
            
        Returns:
            Decision with action, confidence, and reasoning
        """
        self.logger.info("Making decision based on context")
        
        try:
            # Analyze context and find applicable rules
            applicable_rules = self._find_applicable_rules(context)
            
            if not applicable_rules:
                # No specific rules found, use default decision
                decision = self._make_default_decision(context)
            else:
                # Use the best matching rule
                best_rule = self._select_best_rule(applicable_rules)
                decision = self._make_rule_based_decision(context, best_rule)
            
            # Generate alternatives
            alternatives = self._generate_alternatives(context, applicable_rules)
            
            # Update decision history
            self._record_decision(decision, context)
            
            self.total_decisions += 1
            self.logger.info(f"Decision made: {decision.action} (confidence: {decision.confidence:.2f})")
            
            return decision
            
        except Exception as e:
            self.logger.error(f"Error making decision: {e}")
            # Return a safe default decision
            return Decision(
                action="wait_for_more_data",
                confidence=0.1,
                reasoning=f"Error in decision making: {e}",
                alternatives=["retry", "use_default"],
                timestamp=datetime.now(),
                context=context
            )
    
    def _find_applicable_rules(self, context: Dict[str, Any]) -> List[DecisionRule]:
        """Find rules that apply to the current context."""
        applicable_rules = []
        
        for rule in self.rules.values():
            if self._rule_matches_context(rule, context):
                applicable_rules.append(rule)
        
        # Sort by confidence and success rate
        applicable_rules.sort(key=lambda r: (r.confidence, r.success_rate), reverse=True)
        
        return applicable_rules
    
    def _rule_matches_context(self, rule: DecisionRule, context: Dict[str, Any]) -> bool:
        """Check if a rule matches the current context."""
        for condition_key, condition_value in rule.condition.items():
            if condition_key not in context:
                return False
            
            context_value = context[condition_key]
            
            # Handle different types of conditions
            if isinstance(condition_value, dict):
                # Range condition
                if "min" in condition_value and context_value < condition_value["min"]:
                    return False
                if "max" in condition_value and context_value > condition_value["max"]:
                    return False
                if "equals" in condition_value and context_value != condition_value["equals"]:
                    return False
            elif isinstance(condition_value, (list, tuple)):
                # List condition
                if context_value not in condition_value:
                    return False
            else:
                # Direct comparison
                if context_value != condition_value:
                    return False
        
        return True
    
    def _select_best_rule(self, rules: List[DecisionRule]) -> DecisionRule:
        """Select the best rule from applicable rules."""
        if not rules:
            raise ValueError("No applicable rules found")
        
        # Score rules based on confidence, success rate, and recency
        scored_rules = []
        for rule in rules:
            # Calculate time factor (more recent = higher score)
            days_since_used = (datetime.now() - rule.last_used).days
            time_factor = max(0.5, 1.0 - (days_since_used / 30))  # Decay over 30 days
            
            # Combined score
            score = (rule.confidence * 0.4 + 
                    rule.success_rate * 0.4 + 
                    time_factor * 0.2)
            
            scored_rules.append((rule, score))
        
        # Return rule with highest score
        scored_rules.sort(key=lambda x: x[1], reverse=True)
        return scored_rules[0][0]
    
    def _make_rule_based_decision(self, context: Dict[str, Any], rule: DecisionRule) -> Decision:
        """Make a decision based on a specific rule."""
        # Update rule usage
        rule.frequency += 1
        rule.last_used = datetime.now()
        
        # Calculate confidence based on rule and context
        confidence = self._calculate_confidence(rule, context)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(rule, context)
        
        return Decision(
            action=rule.action,
            confidence=confidence,
            reasoning=reasoning,
            alternatives=self._generate_alternatives_from_rule(rule),
            timestamp=datetime.now(),
            context=context
        )
    
    def _make_default_decision(self, context: Dict[str, Any]) -> Decision:
        """Make a default decision when no specific rules apply."""
        # Analyze context to suggest a reasonable default
        context_type = self._classify_context(context)
        
        if context_type == "text_input":
            action = "analyze_text_content"
            reasoning = "Text input detected, will analyze content for patterns"
        elif context_type == "numeric_input":
            action = "calculate_statistics"
            reasoning = "Numeric input detected, will calculate statistical measures"
        elif context_type == "structured_input":
            action = "extract_features"
            reasoning = "Structured input detected, will extract key features"
        else:
            action = "wait_for_more_data"
            reasoning = "Unknown input type, waiting for more context"
        
        return Decision(
            action=action,
            confidence=0.3,  # Low confidence for default decisions
            reasoning=reasoning,
            alternatives=["skip", "request_clarification"],
            timestamp=datetime.now(),
            context=context
        )
    
    def _classify_context(self, context: Dict[str, Any]) -> str:
        """Classify the type of context."""
        if "text" in context or "content" in context:
            return "text_input"
        elif any(isinstance(v, (int, float)) for v in context.values()):
            return "numeric_input"
        elif isinstance(context, dict) and len(context) > 2:
            return "structured_input"
        else:
            return "unknown_input"
    
    def _calculate_confidence(self, rule: DecisionRule, context: Dict[str, Any]) -> float:
        """Calculate confidence for a decision based on rule and context."""
        # Base confidence from rule
        base_confidence = rule.confidence
        
        # Adjust based on context match quality
        match_quality = self._calculate_match_quality(rule, context)
        
        # Adjust based on rule frequency and success
        frequency_factor = min(1.0, rule.frequency / 10)  # Normalize frequency
        success_factor = rule.success_rate
        
        # Combined confidence
        confidence = (base_confidence * 0.4 + 
                     match_quality * 0.3 + 
                     frequency_factor * 0.2 + 
                     success_factor * 0.1)
        
        return min(1.0, max(0.0, confidence))
    
    def _calculate_match_quality(self, rule: DecisionRule, context: Dict[str, Any]) -> float:
        """Calculate how well the context matches the rule conditions."""
        if not rule.condition:
            return 1.0
        
        matches = 0
        total_conditions = len(rule.condition)
        
        for condition_key, condition_value in rule.condition.items():
            if condition_key in context:
                context_value = context[condition_key]
                
                if isinstance(condition_value, dict):
                    # Range condition
                    if "min" in condition_value and "max" in condition_value:
                        if condition_value["min"] <= context_value <= condition_value["max"]:
                            matches += 1
                    elif "equals" in condition_value and context_value == condition_value["equals"]:
                        matches += 1
                elif isinstance(condition_value, (list, tuple)):
                    # List condition
                    if context_value in condition_value:
                        matches += 1
                else:
                    # Direct comparison
                    if context_value == condition_value:
                        matches += 1
        
        return matches / total_conditions if total_conditions > 0 else 1.0
    
    def _generate_reasoning(self, rule: DecisionRule, context: Dict[str, Any]) -> str:
        """Generate human-readable reasoning for a decision."""
        reasoning_parts = []
        
        # Rule-based reasoning
        reasoning_parts.append(f"Rule '{rule.rule_id}' applies (confidence: {rule.confidence:.2f})")
        
        # Context-specific reasoning
        context_features = []
        for key, value in context.items():
            if isinstance(value, (int, float)):
                context_features.append(f"{key}={value}")
            elif isinstance(value, str) and len(value) < 50:
                context_features.append(f"{key}='{value}'")
        
        if context_features:
            reasoning_parts.append(f"Context: {', '.join(context_features[:3])}")
        
        # Success rate reasoning
        if rule.success_rate > 0.7:
            reasoning_parts.append(f"High success rate: {rule.success_rate:.2f}")
        elif rule.success_rate < 0.3:
            reasoning_parts.append(f"Low success rate: {rule.success_rate:.2f} (considering alternatives)")
        
        # Frequency reasoning
        if rule.frequency > 5:
            reasoning_parts.append(f"Frequently used rule (used {rule.frequency} times)")
        
        return ". ".join(reasoning_parts)
    
    def _generate_alternatives(self, context: Dict[str, Any], applicable_rules: List[DecisionRule]) -> List[str]:
        """Generate alternative actions for the current context."""
        alternatives = []
        
        # Add alternatives from other applicable rules
        for rule in applicable_rules[1:3]:  # Next 2 best rules
            alternatives.append(rule.action)
        
        # Add generic alternatives based on context type
        context_type = self._classify_context(context)
        if context_type == "text_input":
            alternatives.extend(["summarize", "extract_keywords", "classify"])
        elif context_type == "numeric_input":
            alternatives.extend(["calculate_trends", "find_outliers", "normalize"])
        elif context_type == "structured_input":
            alternatives.extend(["validate", "transform", "enrich"])
        
        # Add generic alternatives
        alternatives.extend(["skip", "request_clarification", "use_default"])
        
        # Remove duplicates and limit
        unique_alternatives = list(dict.fromkeys(alternatives))
        return unique_alternatives[:self.max_alternatives]
    
    def _generate_alternatives_from_rule(self, rule: DecisionRule) -> List[str]:
        """Generate alternatives based on a specific rule."""
        alternatives = []
        
        # Add rule-specific alternatives
        if "analyze" in rule.action:
            alternatives.extend(["summarize", "classify", "extract"])
        elif "calculate" in rule.action:
            alternatives.extend(["estimate", "approximate", "interpolate"])
        elif "extract" in rule.action:
            alternatives.extend(["filter", "transform", "validate"])
        
        # Add generic alternatives
        alternatives.extend(["skip", "request_clarification"])
        
        return alternatives[:self.max_alternatives]
    
    def _record_decision(self, decision: Decision, context: Dict[str, Any]) -> None:
        """Record a decision in the history."""
        decision_record = {
            "action": decision.action,
            "confidence": decision.confidence,
            "reasoning": decision.reasoning,
            "alternatives": decision.alternatives,
            "timestamp": decision.timestamp.isoformat(),
            "context": context
        }
        
        self.decision_history.append(decision_record)
        
        # Keep only recent history (last 100 decisions)
        if len(self.decision_history) > 100:
            self.decision_history = self.decision_history[-100:]
    
    def update_rule_success(self, rule_id: str, success: bool) -> None:
        """
        Update the success rate of a rule based on feedback.
        
        Args:
            rule_id: ID of the rule to update
            success: Whether the decision was successful
        """
        if rule_id not in self.rules:
            self.logger.warning(f"Rule {rule_id} not found for success update")
            return
        
        rule = self.rules[rule_id]
        
        # Update success rate using exponential moving average
        alpha = self.learning_rate
        if success:
            rule.success_rate = (1 - alpha) * rule.success_rate + alpha * 1.0
        else:
            rule.success_rate = (1 - alpha) * rule.success_rate + alpha * 0.0
        
        self.logger.info(f"Updated rule {rule_id} success rate to {rule.success_rate:.2f}")
    
    def add_rule(self, condition: Dict[str, Any], action: str, reasoning: str = "") -> str:
        """
        Add a new decision rule.
        
        Args:
            condition: Conditions that trigger this rule
            action: Action to take when conditions are met
            reasoning: Explanation for this rule
            
        Returns:
            ID of the created rule
        """
        rule_id = f"rule_{len(self.rules)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        rule = DecisionRule(
            rule_id=rule_id,
            condition=condition,
            action=action,
            confidence=0.5,  # Initial confidence
            reasoning=reasoning,
            frequency=0,
            success_rate=0.5,  # Initial success rate
            created_at=datetime.now(),
            last_used=datetime.now()
        )
        
        self.rules[rule_id] = rule
        self.logger.info(f"Added new rule: {rule_id} -> {action}")
        
        return rule_id
    
    def get_decision_stats(self) -> Dict[str, Any]:
        """Get decision making statistics."""
        if not self.decision_history:
            return {
                "total_decisions": 0,
                "average_confidence": 0.0,
                "success_rate": 0.0,
                "total_rules": len(self.rules)
            }
        
        confidences = [d["confidence"] for d in self.decision_history]
        return {
            "total_decisions": len(self.decision_history),
            "average_confidence": np.mean(confidences),
            "success_rate": self.successful_decisions / max(self.total_decisions, 1),
            "total_rules": len(self.rules),
            "recent_decisions": self.decision_history[-5:]  # Last 5 decisions
        }
    
    def _save_decision_state(self) -> None:
        """Save decision state to local storage."""
        state = {
            "rules": {rid: {
                "condition": rule.condition,
                "action": rule.action,
                "confidence": rule.confidence,
                "reasoning": rule.reasoning,
                "frequency": rule.frequency,
                "success_rate": rule.success_rate,
                "created_at": rule.created_at.isoformat(),
                "last_used": rule.last_used.isoformat()
            } for rid, rule in self.rules.items()},
            "total_decisions": self.total_decisions,
            "successful_decisions": self.successful_decisions
        }
        
        state_file = self.storage_dir / "decision_state.json"
        with open(state_file, 'w') as f:
            json.dump(state, f, indent=2)
        
        self.logger.debug(f"Decision state saved to {state_file}")
    
    def load_state(self) -> None:
        """Load decision state from local storage."""
        state_file = self.storage_dir / "decision_state.json"
        
        if not state_file.exists():
            self.logger.info("No previous decision state found")
            return
        
        try:
            with open(state_file, 'r') as f:
                state = json.load(f)
            
            # Load rules
            self.rules = {}
            for rid, rule_data in state.get("rules", {}).items():
                rule = DecisionRule(
                    rule_id=rid,
                    condition=rule_data["condition"],
                    action=rule_data["action"],
                    confidence=rule_data["confidence"],
                    reasoning=rule_data["reasoning"],
                    frequency=rule_data["frequency"],
                    success_rate=rule_data["success_rate"],
                    created_at=datetime.fromisoformat(rule_data["created_at"]),
                    last_used=datetime.fromisoformat(rule_data["last_used"])
                )
                self.rules[rid] = rule
            
            # Load statistics
            self.total_decisions = state.get("total_decisions", 0)
            self.successful_decisions = state.get("successful_decisions", 0)
            
            self.logger.info(f"Loaded {len(self.rules)} rules from previous state")
            
        except Exception as e:
            self.logger.error(f"Error loading decision state: {e}")
    
    def save_state(self) -> None:
        """Save current decision state."""
        self._save_decision_state() 