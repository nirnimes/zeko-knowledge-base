"""
Anomaly Detector for Zeko AI Pipeline

Detects unusual patterns, outliers, and anomalies in hiring pipeline data
using statistical methods and pattern-based detection.
"""

import asyncio
import logging
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
from collections import defaultdict
import numpy as np
from datetime import datetime
import json

logger = logging.getLogger(__name__)


@dataclass
class Anomaly:
    """Represents a detected anomaly"""
    anomaly_type: str
    confidence: float
    severity: str  # 'low', 'medium', 'high', 'critical'
    entities: List[str]
    metadata: Dict[str, Any]


class AnomalyDetector:
    """
    Detects anomalies and unusual patterns in hiring pipeline data.
    
    Focuses on:
    - Statistical outliers (performance scores, success rates)
    - Behavioral anomalies (unusual interview patterns)
    - Data quality anomalies (missing data, inconsistencies)
    - Temporal anomalies (unusual timing patterns)
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.AnomalyDetector")
        self.outlier_threshold = config.get('outlier_threshold', 2.0)  # Standard deviations
        
    async def detect_anomalies(self, data: Dict[str, Any]) -> List[Anomaly]:
        """
        Main method to detect anomalies in the data.
        
        Args:
            data: Pipeline data containing applicants and interviews
            
        Returns:
            List of detected anomalies
        """
        try:
            self.logger.info("Starting anomaly detection")
            
            anomalies = []
            
            # Detect statistical outliers
            statistical_anomalies = await self._detect_statistical_outliers(data)
            anomalies.extend(statistical_anomalies)
            
            # Detect behavioral anomalies
            behavioral_anomalies = await self._detect_behavioral_anomalies(data)
            anomalies.extend(behavioral_anomalies)
            
            # Detect data quality anomalies
            quality_anomalies = await self._detect_data_quality_anomalies(data)
            anomalies.extend(quality_anomalies)
            
            # Detect temporal anomalies
            temporal_anomalies = await self._detect_temporal_anomalies(data)
            anomalies.extend(temporal_anomalies)
            
            self.logger.info(f"Detected {len(anomalies)} anomalies")
            return anomalies
            
        except Exception as e:
            self.logger.error(f"Error in anomaly detection: {e}")
            raise
    
    async def _detect_statistical_outliers(self, data: Dict[str, Any]) -> List[Anomaly]:
        """Detect statistical outliers in performance scores and success rates"""
        anomalies = []
        
        try:
            # Analyze performance score outliers
            if 'interviews' in data:
                overall_scores = []
                communication_scores = []
                technical_scores = []
                
                for interview in data['interviews']:
                    performance_scores = interview.get('performanceScores', {})
                    
                    overall_score = performance_scores.get('overall', 0.0)
                    if overall_score > 0:
                        overall_scores.append((interview.get('id', ''), overall_score))
                    
                    comm_score = performance_scores.get('communication', 0.0)
                    if comm_score > 0:
                        communication_scores.append((interview.get('id', ''), comm_score))
                    
                    tech_score = performance_scores.get('technical', 0.0)
                    if tech_score > 0:
                        technical_scores.append((interview.get('id', ''), tech_score))
                
                # Detect outliers in overall scores
                if len(overall_scores) > 5:  # Minimum sample size
                    scores = [score for _, score in overall_scores]
                    mean_score = np.mean(scores)
                    std_score = np.std(scores)
                    
                    for interview_id, score in overall_scores:
                        z_score = abs((score - mean_score) / std_score) if std_score > 0 else 0
                        
                        if z_score > self.outlier_threshold:
                            severity = 'critical' if z_score > 3 else 'high' if z_score > 2.5 else 'medium'
                            
                            anomaly = Anomaly(
                                anomaly_type="performance_outlier",
                                confidence=min(z_score / 4.0, 0.95),
                                severity=severity,
                                entities=[interview_id],
                                metadata={
                                    'score_type': 'overall',
                                    'score_value': score,
                                    'z_score': z_score,
                                    'mean': mean_score,
                                    'std': std_score
                                }
                            )
                            anomalies.append(anomaly)
                
                # Detect outliers in communication scores
                if len(communication_scores) > 5:
                    scores = [score for _, score in communication_scores]
                    mean_score = np.mean(scores)
                    std_score = np.std(scores)
                    
                    for interview_id, score in communication_scores:
                        z_score = abs((score - mean_score) / std_score) if std_score > 0 else 0
                        
                        if z_score > self.outlier_threshold:
                            severity = 'critical' if z_score > 3 else 'high' if z_score > 2.5 else 'medium'
                            
                            anomaly = Anomaly(
                                anomaly_type="communication_outlier",
                                confidence=min(z_score / 4.0, 0.9),
                                severity=severity,
                                entities=[interview_id],
                                metadata={
                                    'score_type': 'communication',
                                    'score_value': score,
                                    'z_score': z_score,
                                    'mean': mean_score,
                                    'std': std_score
                                }
                            )
                            anomalies.append(anomaly)
            
            # Analyze success rate outliers
            if 'applicants' in data:
                success_rates = []
                
                for applicant in data['applicants']:
                    success_rate = applicant.get('successRate', 0.0)
                    if success_rate > 0:
                        success_rates.append((applicant.get('id', ''), success_rate))
                
                if len(success_rates) > 5:
                    rates = [rate for _, rate in success_rates]
                    mean_rate = np.mean(rates)
                    std_rate = np.std(rates)
                    
                    for applicant_id, rate in success_rates:
                        z_score = abs((rate - mean_rate) / std_rate) if std_rate > 0 else 0
                        
                        if z_score > self.outlier_threshold:
                            severity = 'critical' if z_score > 3 else 'high' if z_score > 2.5 else 'medium'
                            
                            anomaly = Anomaly(
                                anomaly_type="success_rate_outlier",
                                confidence=min(z_score / 4.0, 0.9),
                                severity=severity,
                                entities=[applicant_id],
                                metadata={
                                    'rate_value': rate,
                                    'z_score': z_score,
                                    'mean': mean_rate,
                                    'std': std_rate
                                }
                            )
                            anomalies.append(anomaly)
                            
        except Exception as e:
            self.logger.error(f"Error detecting statistical outliers: {e}")
            
        return anomalies
    
    async def _detect_behavioral_anomalies(self, data: Dict[str, Any]) -> List[Anomaly]:
        """Detect behavioral anomalies in interview patterns"""
        anomalies = []
        
        try:
            # Detect unusual interview duration patterns
            if 'interviews' in data:
                durations = []
                
                for interview in data['interviews']:
                    duration = interview.get('duration', 0)
                    if duration > 0:
                        durations.append((interview.get('id', ''), duration))
                
                if len(durations) > 3:
                    duration_values = [dur for _, dur in durations]
                    mean_duration = np.mean(duration_values)
                    std_duration = np.std(duration_values)
                    
                    for interview_id, duration in durations:
                        z_score = abs((duration - mean_duration) / std_duration) if std_duration > 0 else 0
                        
                        if z_score > self.outlier_threshold:
                            severity = 'high' if z_score > 2.5 else 'medium'
                            
                            anomaly = Anomaly(
                                anomaly_type="duration_anomaly",
                                confidence=min(z_score / 4.0, 0.8),
                                severity=severity,
                                entities=[interview_id],
                                metadata={
                                    'duration_minutes': duration,
                                    'z_score': z_score,
                                    'mean_duration': mean_duration,
                                    'std_duration': std_duration
                                }
                            )
                            anomalies.append(anomaly)
            
            # Detect unusual hiring decision patterns
            if 'interviews' in data:
                decision_patterns = defaultdict(int)
                
                for interview in data['interviews']:
                    decision = interview.get('hiringDecision', '')
                    if decision:
                        decision_patterns[decision] += 1
                
                # Check for unusual decision distributions
                total_decisions = sum(decision_patterns.values())
                if total_decisions > 10:  # Minimum sample size
                    for decision, count in decision_patterns.items():
                        expected_count = total_decisions / len(decision_patterns)
                        deviation = abs(count - expected_count) / expected_count
                        
                        if deviation > 0.5:  # 50% deviation threshold
                            severity = 'high' if deviation > 1.0 else 'medium'
                            
                            anomaly = Anomaly(
                                anomaly_type="decision_pattern_anomaly",
                                confidence=min(deviation, 0.8),
                                severity=severity,
                                entities=[],  # No specific entities
                                metadata={
                                    'decision': decision,
                                    'actual_count': count,
                                    'expected_count': expected_count,
                                    'deviation': deviation
                                }
                            )
                            anomalies.append(anomaly)
                            
        except Exception as e:
            self.logger.error(f"Error detecting behavioral anomalies: {e}")
            
        return anomalies
    
    async def _detect_data_quality_anomalies(self, data: Dict[str, Any]) -> List[Anomaly]:
        """Detect data quality issues and inconsistencies"""
        anomalies = []
        
        try:
            # Check for missing critical data
            if 'applicants' in data:
                missing_data_applicants = []
                
                for applicant in data['applicants']:
                    missing_fields = []
                    
                    # Check for missing critical fields
                    if not applicant.get('id'):
                        missing_fields.append('id')
                    if not applicant.get('name'):
                        missing_fields.append('name')
                    if not applicant.get('email'):
                        missing_fields.append('email')
                    
                    if missing_fields:
                        missing_data_applicants.append({
                            'applicant_id': applicant.get('id', 'unknown'),
                            'missing_fields': missing_fields
                        })
                
                if missing_data_applicants:
                    anomaly = Anomaly(
                        anomaly_type="missing_critical_data",
                        confidence=0.9,
                        severity='high',
                        entities=[app['applicant_id'] for app in missing_data_applicants],
                        metadata={
                            'missing_data_count': len(missing_data_applicants),
                            'missing_fields_details': missing_data_applicants
                        }
                    )
                    anomalies.append(anomaly)
            
            # Check for data consistency issues
            if 'interviews' in data:
                consistency_issues = []
                
                for interview in data['interviews']:
                    issues = []
                    
                    # Check for score consistency
                    performance_scores = interview.get('performanceScores', {})
                    overall_score = performance_scores.get('overall', 0.0)
                    communication_score = performance_scores.get('communication', 0.0)
                    technical_score = performance_scores.get('technical', 0.0)
                    
                    # Check if overall score is consistent with component scores
                    if overall_score > 0 and (communication_score > 0 or technical_score > 0):
                        component_avg = (communication_score + technical_score) / 2
                        if abs(overall_score - component_avg) > 2.0:  # Significant difference
                            issues.append('score_inconsistency')
                    
                    # Check for impossible values
                    if overall_score > 10 or communication_score > 10 or technical_score > 10:
                        issues.append('impossible_score_values')
                    
                    if issues:
                        consistency_issues.append({
                            'interview_id': interview.get('id', ''),
                            'issues': issues
                        })
                
                if consistency_issues:
                    anomaly = Anomaly(
                        anomaly_type="data_consistency_issue",
                        confidence=0.8,
                        severity='medium',
                        entities=[issue['interview_id'] for issue in consistency_issues],
                        metadata={
                            'consistency_issues_count': len(consistency_issues),
                            'issues_details': consistency_issues
                        }
                    )
                    anomalies.append(anomaly)
                    
        except Exception as e:
            self.logger.error(f"Error detecting data quality anomalies: {e}")
            
        return anomalies
    
    async def _detect_temporal_anomalies(self, data: Dict[str, Any]) -> List[Anomaly]:
        """Detect temporal anomalies in the hiring pipeline"""
        anomalies = []
        
        try:
            # Detect unusual response time patterns
            if 'applicants' in data and 'interviews' in data:
                response_times = []
                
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
                                            'response_time_days': response_time
                                        })
                                except (ValueError, TypeError):
                                    continue
                            break
                
                # Detect unusual response times
                if len(response_times) > 5:
                    times = [rt['response_time_days'] for rt in response_times]
                    mean_time = np.mean(times)
                    std_time = np.std(times)
                    
                    for rt in response_times:
                        z_score = abs((rt['response_time_days'] - mean_time) / std_time) if std_time > 0 else 0
                        
                        if z_score > self.outlier_threshold:
                            severity = 'high' if z_score > 2.5 else 'medium'
                            
                            anomaly = Anomaly(
                                anomaly_type="response_time_anomaly",
                                confidence=min(z_score / 4.0, 0.8),
                                severity=severity,
                                entities=[rt['applicant_id']],
                                metadata={
                                    'response_time_days': rt['response_time_days'],
                                    'z_score': z_score,
                                    'mean_time': mean_time,
                                    'std_time': std_time
                                }
                            )
                            anomalies.append(anomaly)
            
            # Detect unusual interview scheduling patterns
            if 'interviews' in data:
                interview_dates = []
                
                for interview in data['interviews']:
                    interview_date = interview.get('interviewDate', '')
                    if interview_date:
                        try:
                            date = datetime.fromisoformat(interview_date.replace('Z', '+00:00'))
                            interview_dates.append({
                                'interview_id': interview.get('id', ''),
                                'date': date,
                                'day_of_week': date.strftime('%A')
                            })
                        except (ValueError, TypeError):
                            continue
                
                # Check for unusual interview timing (e.g., weekends, late hours)
                for interview_data in interview_dates:
                    date = interview_data['date']
                    day_of_week = interview_data['day_of_week']
                    hour = date.hour
                    
                    # Weekend interviews are unusual
                    if day_of_week in ['Saturday', 'Sunday']:
                        anomaly = Anomaly(
                            anomaly_type="weekend_interview",
                            confidence=0.7,
                            severity='medium',
                            entities=[interview_data['interview_id']],
                            metadata={
                                'day_of_week': day_of_week,
                                'interview_date': date.isoformat(),
                                'hour': hour
                            }
                        )
                        anomalies.append(anomaly)
                    
                    # Very late or early interviews
                    if hour < 6 or hour > 22:
                        anomaly = Anomaly(
                            anomaly_type="unusual_interview_time",
                            confidence=0.6,
                            severity='low',
                            entities=[interview_data['interview_id']],
                            metadata={
                                'day_of_week': day_of_week,
                                'interview_date': date.isoformat(),
                                'hour': hour
                            }
                        )
                        anomalies.append(anomaly)
                        
        except Exception as e:
            self.logger.error(f"Error detecting temporal anomalies: {e}")
            
        return anomalies
    
    async def validate_anomalies(self, anomalies: List[Anomaly]) -> List[Anomaly]:
        """Statistically validate detected anomalies (e.g., Grubbs' test for outliers)."""
        import scipy.stats as stats
        validated = []
        try:
            for anomaly in anomalies:
                if anomaly.anomaly_type.endswith("outlier") and 'z_score' in anomaly.metadata:
                    # Example: Grubbs' test (placeholder logic)
                    z = anomaly.metadata['z_score']
                    anomaly.metadata['grubbs_significant'] = z > 2.5
                validated.append(anomaly)
        except Exception as e:
            self.logger.error(f"Error validating anomalies: {e}")
        return validated
    
    async def get_anomaly_summary(self, anomalies: List[Anomaly]) -> Dict[str, Any]:
        """Generate a summary of detected anomalies"""
        try:
            summary = {
                'total_anomalies': len(anomalies),
                'anomaly_types': defaultdict(int),
                'severity_distribution': defaultdict(int),
                'confidence_distribution': defaultdict(int),
                'critical_anomalies': [],
                'high_priority_anomalies': []
            }
            
            for anomaly in anomalies:
                summary['anomaly_types'][anomaly.anomaly_type] += 1
                summary['severity_distribution'][anomaly.severity] += 1
                
                # Categorize confidence levels
                if anomaly.confidence >= 0.8:
                    summary['confidence_distribution']['high'] += 1
                elif anomaly.confidence >= 0.6:
                    summary['confidence_distribution']['medium'] += 1
                else:
                    summary['confidence_distribution']['low'] += 1
                
                # Track critical and high priority anomalies
                if anomaly.severity == 'critical':
                    summary['critical_anomalies'].append({
                        'type': anomaly.anomaly_type,
                        'confidence': anomaly.confidence,
                        'entities': anomaly.entities
                    })
                elif anomaly.severity == 'high':
                    summary['high_priority_anomalies'].append({
                        'type': anomaly.anomaly_type,
                        'confidence': anomaly.confidence,
                        'entities': anomaly.entities
                    })
            
            return summary
            
        except Exception as e:
            self.logger.error(f"Error generating anomaly summary: {e}")
            return {} 