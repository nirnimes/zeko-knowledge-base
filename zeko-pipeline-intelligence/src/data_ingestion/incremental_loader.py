"""
Incremental Loader for Zeko AI Pipeline Intelligence.

This module handles incremental data loading with deduplication,
state management, and error recovery.
"""

import logging
import json
import os
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
from dataclasses import dataclass, asdict


@dataclass
class ProcessingState:
    """Represents the current processing state."""
    last_processed_timestamp: str
    processed_candidate_ids: Set[str]
    processed_response_ids: Set[str]
    total_records_processed: int
    last_error: Optional[str] = None
    last_successful_run: Optional[str] = None


class IncrementalLoader:
    """Handles incremental loading of pipeline data."""
    
    def __init__(self, state_file_path: str = "processing_state.json"):
        self.logger = logging.getLogger(__name__)
        self.state_file_path = state_file_path
        self.state = self._load_state()
        
    def _load_state(self) -> ProcessingState:
        """Load processing state from file."""
        try:
            if os.path.exists(self.state_file_path):
                with open(self.state_file_path, 'r') as f:
                    data = json.load(f)
                    return ProcessingState(
                        last_processed_timestamp=data.get('last_processed_timestamp', ''),
                        processed_candidate_ids=set(data.get('processed_candidate_ids', [])),
                        processed_response_ids=set(data.get('processed_response_ids', [])),
                        total_records_processed=data.get('total_records_processed', 0),
                        last_error=data.get('last_error'),
                        last_successful_run=data.get('last_successful_run')
                    )
        except Exception as e:
            self.logger.warning(f"Could not load state file: {e}")
            
        return ProcessingState(
            last_processed_timestamp='',
            processed_candidate_ids=set(),
            processed_response_ids=set(),
            total_records_processed=0
        )
        
    def _save_state(self):
        """Save current processing state to file."""
        try:
            state_dict = asdict(self.state)
            state_dict['processed_candidate_ids'] = list(self.state.processed_candidate_ids)
            state_dict['processed_response_ids'] = list(self.state.processed_response_ids)
            
            with open(self.state_file_path, 'w') as f:
                json.dump(state_dict, f, indent=2)
        except Exception as e:
            self.logger.error(f"Could not save state file: {e}")
            
    async def load_applicant_data(self, applicant_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Load applicant data incrementally, skipping already processed records."""
        new_records = []
        
        try:
            for record in applicant_records:
                candidate_id = record.get('candidateId')
                if not candidate_id:
                    continue
                    
                # Skip if already processed
                if candidate_id in self.state.processed_candidate_ids:
                    self.logger.debug(f"Skipping already processed candidate: {candidate_id}")
                    continue
                    
                # Check timestamp for incremental loading
                created_at = record.get('createdAt', '')
                if created_at and self.state.last_processed_timestamp:
                    if created_at <= self.state.last_processed_timestamp:
                        self.logger.debug(f"Skipping old record: {candidate_id}")
                        continue
                        
                new_records.append(record)
                self.state.processed_candidate_ids.add(candidate_id)
                
            self.logger.info(f"Loaded {len(new_records)} new applicant records")
            
        except Exception as e:
            self.logger.error(f"Error loading applicant data: {e}")
            self.state.last_error = str(e)
            
        return new_records
        
    async def load_interview_data(self, interview_records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Load interview data incrementally, skipping already processed records."""
        new_records = []
        
        try:
            for record in interview_records:
                response_id = record.get('responseId')
                if not response_id:
                    continue
                    
                # Skip if already processed
                if response_id in self.state.processed_response_ids:
                    self.logger.debug(f"Skipping already processed interview: {response_id}")
                    continue
                    
                # Check timestamp for incremental loading
                created_at = record.get('createdAt', '')
                if created_at and self.state.last_processed_timestamp:
                    if created_at <= self.state.last_processed_timestamp:
                        self.logger.debug(f"Skipping old record: {response_id}")
                        continue
                        
                new_records.append(record)
                self.state.processed_response_ids.add(response_id)
                
            self.logger.info(f"Loaded {len(new_records)} new interview records")
            
        except Exception as e:
            self.logger.error(f"Error loading interview data: {e}")
            self.state.last_error = str(e)
            
        return new_records
        
    async def update_processing_state(self, records_processed: int, latest_timestamp: str = None):
        """Update processing state after successful processing."""
        try:
            self.state.total_records_processed += records_processed
            self.state.last_successful_run = datetime.now().isoformat()
            self.state.last_error = None
            
            if latest_timestamp:
                self.state.last_processed_timestamp = latest_timestamp
                
            self._save_state()
            self.logger.info(f"Updated processing state: {records_processed} records processed")
            
        except Exception as e:
            self.logger.error(f"Error updating processing state: {e}")
            
    async def get_processing_stats(self) -> Dict[str, Any]:
        """Get current processing statistics."""
        return {
            'total_records_processed': self.state.total_records_processed,
            'processed_candidates': len(self.state.processed_candidate_ids),
            'processed_interviews': len(self.state.processed_response_ids),
            'last_processed_timestamp': self.state.last_processed_timestamp,
            'last_successful_run': self.state.last_successful_run,
            'last_error': self.state.last_error
        }
        
    async def reset_processing_state(self):
        """Reset processing state (useful for testing or full reprocessing)."""
        try:
            self.state = ProcessingState(
                last_processed_timestamp='',
                processed_candidate_ids=set(),
                processed_response_ids=set(),
                total_records_processed=0
            )
            self._save_state()
            self.logger.info("Processing state reset")
            
        except Exception as e:
            self.logger.error(f"Error resetting processing state: {e}")
            
    async def get_unprocessed_records(self, all_records: List[Dict[str, Any]], record_type: str) -> List[Dict[str, Any]]:
        """Get records that haven't been processed yet."""
        unprocessed = []
        
        try:
            id_field = 'candidateId' if record_type == 'applicant' else 'responseId'
            processed_ids = self.state.processed_candidate_ids if record_type == 'applicant' else self.state.processed_response_ids
            
            for record in all_records:
                record_id = record.get(id_field)
                if record_id and record_id not in processed_ids:
                    unprocessed.append(record)
                    
        except Exception as e:
            self.logger.error(f"Error getting unprocessed records: {e}")
            
        return unprocessed 