"""
Pipeline monitor for Zeko AI Pipeline Intelligence.
Monitors for new data files and triggers processing automatically.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import json
import logging
from pathlib import Path
import time
from dataclasses import dataclass

@dataclass
class MonitoringStats:
    """Statistics for monitoring operations."""
    total_files_processed: int
    last_check_time: datetime
    monitoring_duration: float
    errors_count: int
    success_rate: float

class ZekoPipelineMonitor:
    """
    Monitors the Zeko hiring pipeline for new data and triggers processing.
    Implements incremental monitoring with configurable intervals.
    """
    
    def __init__(self, processor: 'ZekoPipelineProcessor', config: Dict[str, Any]):
        """
        Initialize the pipeline monitor.
        
        Args:
            processor: ZekoPipelineProcessor instance for data processing
            config: Configuration dictionary
        """
        self.processor = processor
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.last_check = datetime.now()
        self.monitoring = False
        self.monitoring_stats = {
            "total_files_processed": 0,
            "last_check_time": None,
            "monitoring_duration": 0.0,
            "errors_count": 0,
            "success_rate": 0.0
        }
        self.start_time = None
        
    async def start_monitoring(self, interval_minutes: int = 5):
        """
        Start continuous monitoring of pipeline data.
        
        Args:
            interval_minutes: Interval between monitoring checks in minutes
        """
        self.monitoring = True
        self.start_time = datetime.now()
        self.logger.info(f"Starting pipeline monitoring with {interval_minutes} minute intervals")
        
        while self.monitoring:
            try:
                start_check = time.time()
                await self._check_for_new_data()
                check_duration = time.time() - start_check
                
                # Update monitoring stats
                self.monitoring_stats["last_check_time"] = datetime.now()
                self.monitoring_stats["monitoring_duration"] = check_duration
                
                self.logger.debug(f"Monitoring check completed in {check_duration:.2f} seconds")
                
                # Wait for next check
                await asyncio.sleep(interval_minutes * 60)
                
            except Exception as e:
                self.logger.error(f"Monitoring error: {str(e)}")
                self.monitoring_stats["errors_count"] += 1
                await asyncio.sleep(60)  # Wait 1 minute before retrying
    
    def stop_monitoring(self):
        """Stop the monitoring process."""
        self.monitoring = False
        if self.start_time:
            total_duration = (datetime.now() - self.start_time).total_seconds()
            self.monitoring_stats["monitoring_duration"] = total_duration
            self.logger.info(f"Pipeline monitoring stopped after {total_duration:.2f} seconds")
        else:
            self.logger.info("Pipeline monitoring stopped")
    
    async def _check_for_new_data(self):
        """Check for new data and process if found."""
        files_processed = 0
        errors = 0
        
        try:
            # Check for new applicant data
            applicant_files = self._get_new_files(self.config['APPLICANT_DATA_PATH'], self.last_check)
            for file_path in applicant_files:
                try:
                    await self._process_applicant_file(file_path)
                    files_processed += 1
                except Exception as e:
                    errors += 1
                    self.logger.error(f"Error processing applicant file {file_path}: {e}")
            
            # Check for new interview data
            interview_files = self._get_new_files(self.config['INTERVIEW_DATA_PATH'], self.last_check)
            for file_path in interview_files:
                try:
                    await self._process_interview_file(file_path)
                    files_processed += 1
                except Exception as e:
                    errors += 1
                    self.logger.error(f"Error processing interview file {file_path}: {e}")
            
            # Update stats
            self.monitoring_stats["total_files_processed"] += files_processed
            self.monitoring_stats["errors_count"] += errors
            
            if files_processed > 0:
                success_rate = (files_processed - errors) / files_processed
                self.monitoring_stats["success_rate"] = success_rate
                self.logger.info(f"Processed {files_processed} files with {errors} errors (success rate: {success_rate:.2%})")
            
            self.last_check = datetime.now()
            
        except Exception as e:
            self.logger.error(f"Error in monitoring check: {e}")
            self.monitoring_stats["errors_count"] += 1
    
    def _get_new_files(self, directory: str, since: datetime) -> List[Path]:
        """
        Get files modified since the last check.
        
        Args:
            directory: Directory to check for files
            since: Timestamp to check since
            
        Returns:
            List of file paths that have been modified since the given time
        """
        directory_path = Path(directory)
        if not directory_path.exists():
            self.logger.warning(f"Directory {directory} does not exist")
            return []
        
        new_files = []
        try:
            for file_path in directory_path.glob("*.json"):
                if datetime.fromtimestamp(file_path.stat().st_mtime) > since:
                    new_files.append(file_path)
                    self.logger.debug(f"Found new file: {file_path}")
        except Exception as e:
            self.logger.error(f"Error scanning directory {directory}: {e}")
        
        return new_files
    
    async def _process_applicant_file(self, file_path: Path):
        """
        Process a new applicant data file.
        
        Args:
            file_path: Path to the applicant data file
        """
        try:
            self.logger.info(f"Processing applicant file: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            result = await self.processor.process_applicant_pipeline(data)
            
            if result.success:
                self.logger.info(f"Successfully processed applicant file {file_path}: {result.processed_count} applicants")
            else:
                self.logger.warning(f"Errors in processing {file_path}: {result.errors}")
                
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in applicant file {file_path}: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Error processing applicant file {file_path}: {e}")
            raise
    
    async def _process_interview_file(self, file_path: Path):
        """
        Process a new interview data file.
        
        Args:
            file_path: Path to the interview data file
        """
        try:
            self.logger.info(f"Processing interview file: {file_path}")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            result = await self.processor.process_interview_pipeline(data)
            
            if result.success:
                self.logger.info(f"Successfully processed interview file {file_path}: {result.processed_count} interviews")
            else:
                self.logger.warning(f"Errors in processing {file_path}: {result.errors}")
                
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in interview file {file_path}: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Error processing interview file {file_path}: {e}")
            raise
    
    def get_monitoring_stats(self) -> MonitoringStats:
        """
        Get monitoring statistics.
        
        Returns:
            MonitoringStats object with current monitoring statistics
        """
        return MonitoringStats(
            total_files_processed=self.monitoring_stats["total_files_processed"],
            last_check_time=self.monitoring_stats["last_check_time"],
            monitoring_duration=self.monitoring_stats["monitoring_duration"],
            errors_count=self.monitoring_stats["errors_count"],
            success_rate=self.monitoring_stats["success_rate"]
        )
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current monitoring status.
        
        Returns:
            Dictionary containing monitoring status information
        """
        return {
            "monitoring_active": self.monitoring,
            "last_check": self.last_check.isoformat() if self.last_check else None,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "stats": self.monitoring_stats,
            "config": {
                "applicant_data_path": self.config.get('APPLICANT_DATA_PATH'),
                "interview_data_path": self.config.get('INTERVIEW_DATA_PATH')
            }
        }
    
    async def process_single_file(self, file_path: Path, file_type: str = "auto") -> bool:
        """
        Process a single file manually.
        
        Args:
            file_path: Path to the file to process
            file_type: Type of file ("applicant", "interview", or "auto" for auto-detection)
            
        Returns:
            True if processing was successful, False otherwise
        """
        try:
            if file_type == "auto":
                # Auto-detect file type based on content
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if "applicants" in data.get("data", {}):
                    file_type = "applicant"
                elif "responses" in data.get("data", {}):
                    file_type = "interview"
                else:
                    self.logger.error(f"Could not determine file type for {file_path}")
                    return False
            
            if file_type == "applicant":
                await self._process_applicant_file(file_path)
            elif file_type == "interview":
                await self._process_interview_file(file_path)
            else:
                self.logger.error(f"Unknown file type: {file_type}")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error processing single file {file_path}: {e}")
            return False
    
    def validate_data_paths(self) -> Dict[str, bool]:
        """
        Validate that data paths exist and are accessible.
        
        Returns:
            Dictionary with validation results for each path
        """
        validation_results = {}
        
        paths_to_check = {
            "applicant_data_path": self.config.get('APPLICANT_DATA_PATH'),
            "interview_data_path": self.config.get('INTERVIEW_DATA_PATH')
        }
        
        for path_name, path_str in paths_to_check.items():
            if not path_str:
                validation_results[path_name] = False
                continue
                
            path = Path(path_str)
            validation_results[path_name] = path.exists() and path.is_dir()
            
            if not validation_results[path_name]:
                self.logger.warning(f"Data path {path_name} ({path_str}) does not exist or is not a directory")
        
        return validation_results 