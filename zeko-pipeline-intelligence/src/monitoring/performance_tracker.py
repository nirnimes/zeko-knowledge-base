"""
Performance tracker for Zeko AI Pipeline Intelligence.
Tracks system performance metrics and provides analytics.
"""

from typing import Dict, List, Any, Optional
import logging
from datetime import datetime, timedelta
import time
from dataclasses import dataclass

@dataclass
class PerformanceMetrics:
    """Performance metrics for the system."""
    processing_time: float
    memory_usage: float
    cpu_usage: float
    throughput: float
    error_rate: float
    timestamp: datetime

class PerformanceTracker:
    """Tracks and analyzes system performance metrics."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.metrics_history: List[PerformanceMetrics] = []
        self.start_time = datetime.now()
    
    def record_metric(self, metric: PerformanceMetrics):
        """Record a performance metric."""
        self.metrics_history.append(metric)
        
        # Keep only last 1000 metrics
        if len(self.metrics_history) > 1000:
            self.metrics_history = self.metrics_history[-1000:]
    
    def get_average_metrics(self, hours: int = 24) -> Dict[str, float]:
        """Get average metrics for the specified time period."""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_metrics = [
            m for m in self.metrics_history 
            if m.timestamp > cutoff_time
        ]
        
        if not recent_metrics:
            return {}
        
        return {
            "avg_processing_time": sum(m.processing_time for m in recent_metrics) / len(recent_metrics),
            "avg_memory_usage": sum(m.memory_usage for m in recent_metrics) / len(recent_metrics),
            "avg_cpu_usage": sum(m.cpu_usage for m in recent_metrics) / len(recent_metrics),
            "avg_throughput": sum(m.throughput for m in recent_metrics) / len(recent_metrics),
            "avg_error_rate": sum(m.error_rate for m in recent_metrics) / len(recent_metrics)
        }
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get a summary of system performance."""
        if not self.metrics_history:
            return {"status": "No metrics available"}
        
        latest_metrics = self.metrics_history[-1]
        avg_metrics = self.get_average_metrics()
        
        return {
            "uptime": (datetime.now() - self.start_time).total_seconds(),
            "total_metrics_recorded": len(self.metrics_history),
            "latest_metrics": {
                "processing_time": latest_metrics.processing_time,
                "memory_usage": latest_metrics.memory_usage,
                "cpu_usage": latest_metrics.cpu_usage,
                "throughput": latest_metrics.throughput,
                "error_rate": latest_metrics.error_rate
            },
            "average_metrics": avg_metrics
        } 