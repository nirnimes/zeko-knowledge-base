"""
Temporal Dynamics Analyzer for Zeko AI Pipeline

Analyzes time-dependent patterns and trends in hiring pipeline data,
including seasonal cycles, response time patterns, and temporal correlations.
"""

import asyncio
import logging
from dataclasses import dataclass
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict
import networkx as nx
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)


@dataclass
class TemporalPattern:
    """Represents a discovered temporal pattern"""
    pattern_type: str
    confidence: float
    time_range: Tuple[datetime, datetime]
    entities: List[str]
    metadata: Dict[str, Any]


class TemporalAnalyzer:
    """
    Analyzes temporal dynamics and time-dependent patterns in hiring pipeline data.
    
    Focuses on:
    - Temporal pattern detection (seasonal cycles, trends)
    - Cyclical behavior analysis (weekly patterns)
    - Response time patterns
    - Temporal correlations
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.TemporalAnalyzer")
        
    async def analyze_temporal_patterns(self, data: Dict[str, Any]) -> List[TemporalPattern]:
        """
        Main method to analyze temporal patterns in the data.
        
        Args:
            data: Pipeline data containing applicants and interviews
            
        Returns:
            List of discovered temporal patterns
        """
        try:
            self.logger.info("Starting temporal pattern analysis")
            
            patterns = []
            
            # Analyze seasonal patterns
            seasonal_patterns = await self._analyze_seasonal_patterns(data)
            patterns.extend(seasonal_patterns)
            
            # Analyze weekly patterns
            weekly_patterns = await self._analyze_weekly_patterns(data)
            patterns.extend(weekly_patterns)
            
            # Analyze response time patterns
            response_patterns = await self._analyze_response_time_patterns(data)
            patterns.extend(response_patterns)
            
            # Analyze temporal correlations
            correlation_patterns = await self._analyze_temporal_correlations(data)
            patterns.extend(correlation_patterns)
            
            self.logger.info(f"Discovered {len(patterns)} temporal patterns")
            return patterns
            
        except Exception as e:
            self.logger.error(f"Error in temporal pattern analysis: {e}")
            raise
    
    async def _analyze_seasonal_patterns(self, data: Dict[str, Any]) -> List[TemporalPattern]:
        """Analyze seasonal hiring cycles and patterns"""
        patterns = []
        
        try:
            # Group data by month/season
            monthly_data = defaultdict(list)
            
            if 'applicants' in data:
                for applicant in data['applicants']:
                    application_date = applicant.get('applicationDate', '')
                    if application_date:
                        try:
                            date = datetime.fromisoformat(application_date.replace('Z', '+00:00'))
                            month_key = date.strftime('%Y-%m')
                            monthly_data[month_key].append({
                                'applicant_id': applicant.get('id', ''),
                                'success_rate': applicant.get('successRate', 0.0),
                                'experience_level': applicant.get('experienceLevel', '')
                            })
                        except (ValueError, TypeError):
                            continue
            
            # Analyze seasonal trends
            if len(monthly_data) > 3:  # Need at least 3 months of data
                for month, applicants in monthly_data.items():
                    if len(applicants) > 2:  # Minimum sample size
                        avg_success_rate = sum(app['success_rate'] for app in applicants) / len(applicants)
                        
                        # Determine season
                        try:
                            month_date = datetime.strptime(month, '%Y-%m')
                            if month_date.month in [12, 1, 2]:
                                season = 'winter'
                            elif month_date.month in [3, 4, 5]:
                                season = 'spring'
                            elif month_date.month in [6, 7, 8]:
                                season = 'summer'
                            else:
                                season = 'fall'
                        except:
                            season = 'unknown'
                        
                        pattern = TemporalPattern(
                            pattern_type="seasonal_hiring_pattern",
                            confidence=0.7,
                            time_range=(datetime.strptime(month, '%Y-%m'), 
                                      datetime.strptime(month, '%Y-%m')),
                            entities=[app['applicant_id'] for app in applicants],
                            metadata={
                                'season': season,
                                'month': month,
                                'applicant_count': len(applicants),
                                'average_success_rate': avg_success_rate,
                                'experience_levels': list(set(app['experience_level'] for app in applicants))
                            }
                        )
                        patterns.append(pattern)
                        
        except Exception as e:
            self.logger.error(f"Error analyzing seasonal patterns: {e}")
            
        return patterns
    
    async def _analyze_weekly_patterns(self, data: Dict[str, Any]) -> List[TemporalPattern]:
        """Analyze weekly patterns in interview scheduling and performance"""
        patterns = []
        
        try:
            # Group interviews by day of week
            weekly_data = defaultdict(list)
            
            if 'interviews' in data:
                for interview in data['interviews']:
                    interview_date = interview.get('interviewDate', '')
                    if interview_date:
                        try:
                            date = datetime.fromisoformat(interview_date.replace('Z', '+00:00'))
                            day_of_week = date.strftime('%A')
                            weekly_data[day_of_week].append({
                                'interview_id': interview.get('id', ''),
                                'performance_scores': interview.get('performanceScores', {}),
                                'hiring_decision': interview.get('hiringDecision', '')
                            })
                        except (ValueError, TypeError):
                            continue
            
            # Analyze weekly patterns
            for day, interviews in weekly_data.items():
                if len(interviews) > 1:  # Minimum sample size
                    # Calculate average performance by day
                    overall_scores = []
                    for interview in interviews:
                        overall_score = interview['performance_scores'].get('overall', 0.0)
                        if overall_score > 0:
                            overall_scores.append(overall_score)
                    
                    if overall_scores:
                        avg_performance = sum(overall_scores) / len(overall_scores)
                        
                        pattern = TemporalPattern(
                            pattern_type="weekly_performance_pattern",
                            confidence=0.6,
                            time_range=(datetime.now(), datetime.now()),  # Placeholder
                            entities=[interview['interview_id'] for interview in interviews],
                            metadata={
                                'day_of_week': day,
                                'interview_count': len(interviews),
                                'average_performance': avg_performance,
                                'performance_scores': overall_scores
                            }
                        )
                        patterns.append(pattern)
                        
        except Exception as e:
            self.logger.error(f"Error analyzing weekly patterns: {e}")
            
        return patterns
    
    async def _analyze_response_time_patterns(self, data: Dict[str, Any]) -> List[TemporalPattern]:
        """Analyze response time patterns in the hiring pipeline"""
        patterns = []
        
        try:
            response_times = []
            
            if 'applicants' in data and 'interviews' in data:
                for applicant in data['applicants']:
                    application_date = applicant.get('applicationDate', '')
                    applicant_id = applicant.get('id', '')
                    
                    # Find matching interview
                    for interview in data['interviews']:
                        if interview.get('applicantId') == applicant_id:
                            interview_date = interview.get('interviewDate', '')
                            
                            if application_date and interview_date:
                                try:
                                    app_date = datetime.fromisoformat(application_date.replace('Z', '+00:00'))
                                    int_date = datetime.fromisoformat(interview_date.replace('Z', '+00:00'))
                                    
                                    response_time = (int_date - app_date).days
                                    if response_time >= 0:
                                        response_times.append({
                                            'applicant_id': applicant_id,
                                            'response_time_days': response_time,
                                            'success_rate': applicant.get('successRate', 0.0)
                                        })
                                except (ValueError, TypeError):
                                    continue
                            break
            
            # Analyze response time patterns
            if response_times:
                # Group by response time ranges
                time_ranges = {
                    'fast': [0, 7],      # 0-7 days
                    'medium': [8, 21],    # 8-21 days
                    'slow': [22, 100]     # 22+ days
                }
                
                for range_name, (min_days, max_days) in time_ranges.items():
                    range_applicants = [
                        rt for rt in response_times 
                        if min_days <= rt['response_time_days'] <= max_days
                    ]
                    
                    if range_applicants:
                        avg_success_rate = sum(rt['success_rate'] for rt in range_applicants) / len(range_applicants)
                        avg_response_time = sum(rt['response_time_days'] for rt in range_applicants) / len(range_applicants)
                        
                        pattern = TemporalPattern(
                            pattern_type="response_time_pattern",
                            confidence=0.8,
                            time_range=(datetime.now(), datetime.now()),  # Placeholder
                            entities=[rt['applicant_id'] for rt in range_applicants],
                            metadata={
                                'response_time_range': range_name,
                                'min_days': min_days,
                                'max_days': max_days,
                                'average_response_time': avg_response_time,
                                'average_success_rate': avg_success_rate,
                                'applicant_count': len(range_applicants)
                            }
                        )
                        patterns.append(pattern)
                        
        except Exception as e:
            self.logger.error(f"Error analyzing response time patterns: {e}")
            
        return patterns
    
    async def _analyze_temporal_correlations(self, data: Dict[str, Any]) -> List[TemporalPattern]:
        """Analyze temporal correlations between different variables"""
        patterns = []
        
        try:
            # Time-based success rate analysis
            if 'applicants' in data:
                time_success_pairs = []
                
                for applicant in data['applicants']:
                    application_date = applicant.get('applicationDate', '')
                    success_rate = applicant.get('successRate', 0.0)
                    
                    if application_date and success_rate > 0:
                        try:
                            date = datetime.fromisoformat(application_date.replace('Z', '+00:00'))
                            time_success_pairs.append((date, success_rate))
                        except (ValueError, TypeError):
                            continue
                
                # Analyze temporal trends
                if len(time_success_pairs) > 5:  # Minimum sample size
                    # Sort by date
                    time_success_pairs.sort(key=lambda x: x[0])
                    
                    # Calculate trend
                    dates = [pair[0] for pair in time_success_pairs]
                    success_rates = [pair[1] for pair in time_success_pairs]
                    
                    # Simple trend calculation
                    if len(success_rates) > 1:
                        trend = (success_rates[-1] - success_rates[0]) / len(success_rates)
                        
                        pattern = TemporalPattern(
                            pattern_type="temporal_success_trend",
                            confidence=0.6,
                            time_range=(dates[0], dates[-1]),
                            entities=[],  # No specific entities for trend
                            metadata={
                                'trend_direction': 'increasing' if trend > 0 else 'decreasing',
                                'trend_magnitude': abs(trend),
                                'start_date': dates[0].isoformat(),
                                'end_date': dates[-1].isoformat(),
                                'data_points': len(time_success_pairs)
                            }
                        )
                        patterns.append(pattern)
                        
        except Exception as e:
            self.logger.error(f"Error analyzing temporal correlations: {e}")
            
        return patterns
    
    async def validate_temporal_patterns(self, patterns: List[TemporalPattern]) -> List[TemporalPattern]:
        """Statistically validate detected temporal patterns (e.g., trend significance)."""
        import scipy.stats as stats
        validated = []
        try:
            for pattern in patterns:
                if pattern.pattern_type == "temporal_success_trend":
                    # Example: linear regression for trend
                    y = pattern.metadata.get('success_rates', [])
                    x = list(range(len(y)))
                    if len(y) > 1:
                        slope, intercept, r, p, std = stats.linregress(x, y)
                        pattern.metadata['trend_slope'] = slope
                        pattern.metadata['p_value'] = p
                        pattern.metadata['statistically_significant'] = p < 0.05
                validated.append(pattern)
        except Exception as e:
            self.logger.error(f"Error validating temporal patterns: {e}")
        return validated
    
    async def get_temporal_summary(self, patterns: List[TemporalPattern]) -> Dict[str, Any]:
        """Generate a summary of temporal patterns"""
        try:
            summary = {
                'total_patterns': len(patterns),
                'pattern_types': defaultdict(int),
                'confidence_distribution': defaultdict(int),
                'time_ranges': [],
                'seasonal_insights': {},
                'weekly_insights': {}
            }
            
            for pattern in patterns:
                summary['pattern_types'][pattern.pattern_type] += 1
                
                # Categorize confidence levels
                if pattern.confidence >= 0.8:
                    summary['confidence_distribution']['high'] += 1
                elif pattern.confidence >= 0.6:
                    summary['confidence_distribution']['medium'] += 1
                else:
                    summary['confidence_distribution']['low'] += 1
                
                # Extract specific insights
                if pattern.pattern_type == "seasonal_hiring_pattern":
                    season = pattern.metadata.get('season', 'unknown')
                    if season not in summary['seasonal_insights']:
                        summary['seasonal_insights'][season] = []
                    summary['seasonal_insights'][season].append({
                        'month': pattern.metadata.get('month', ''),
                        'success_rate': pattern.metadata.get('average_success_rate', 0.0)
                    })
                
                elif pattern.pattern_type == "weekly_performance_pattern":
                    day = pattern.metadata.get('day_of_week', 'unknown')
                    if day not in summary['weekly_insights']:
                        summary['weekly_insights'][day] = []
                    summary['weekly_insights'][day].append({
                        'performance': pattern.metadata.get('average_performance', 0.0),
                        'interview_count': pattern.metadata.get('interview_count', 0)
                    })
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error generating temporal summary: {e}")
            return {} 