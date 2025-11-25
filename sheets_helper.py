import gspread
from google.oauth2.service_account import Credentials
from typing import Dict, List, Optional
import logging
from config import SheetsConfig, PathConfig

class SheetsHelper:
    def __init__(self, credentials_file: str = "credentials.json"):
        self.config = SheetsConfig()
        self.logger = logging.getLogger(__name__)
        self.client = self._authenticate(credentials_file)
    
    def _authenticate(self, credentials_file: str) -> gspread.Client:
        """Authenticate with Google Sheets API"""
        try:
            creds = Credentials.from_service_account_file(
                credentials_file, scopes=self.config.SCOPE
            )
            return gspread.authorize(creds)
        except Exception as e:
            self.logger.error(f"Google Sheets authentication failed: {e}")
            raise
    
    def get_pending_tasks(self, sheet_url: str) -> List[Dict]:
        """Get all rows with Status=PENDING - ALWAYS uses first worksheet"""
        try:
            spreadsheet = self.client.open_by_url(sheet_url)
            sheet = spreadsheet.sheet1  # ALWAYS use first worksheet
            records = sheet.get_all_records()
            
            pending_tasks = []
            for i, record in enumerate(records, start=2):  # start=2 for 1-based + header
                if record.get('Status') == self.config.STATUS_PENDING:
                    record['row_number'] = i
                    pending_tasks.append(record)
            
            self.logger.info(f"Found {len(pending_tasks)} pending tasks")
            return pending_tasks
        except Exception as e:
            self.logger.error(f"Failed to get pending tasks: {e}")
            return []
    
    def update_task_status(self, sheet_url: str, row_number: int, updates: Dict) -> bool:
        """Update task status and other fields - ALWAYS uses first worksheet"""
        try:
            spreadsheet = self.client.open_by_url(sheet_url)
            sheet = spreadsheet.sheet1  # ALWAYS use first worksheet
            
            # Map column names to indices
            headers = sheet.row_values(1)
            column_map = {header: idx + 1 for idx, header in enumerate(headers)}
            
            for field, value in updates.items():
                if field in column_map:
                    sheet.update_cell(row_number, column_map[field], value)
            
            return True
        except Exception as e:
            self.logger.error(f"Failed to update task status: {e}")
            return False
    
    def mark_in_progress(self, sheet_url: str, row_number: int, used_api: bool = False) -> bool:
        """Mark task as IN_PROGRESS"""
        updates = {
            'Status': self.config.STATUS_IN_PROGRESS,
            'UsedByAPI': str(used_api).upper()
        }
        return self.update_task_status(sheet_url, row_number, updates)
    
    def mark_completed(self, sheet_url: str, row_number: int, output_data: Dict) -> bool:
        """Mark task as DONE with output data"""
        updates = {
            'Status': self.config.STATUS_DONE,
            'OutputFile': output_data.get('output_file', ''),
            'Title': output_data.get('title', ''),
            'Description': output_data.get('description', ''),
            'TagsCSV': output_data.get('tags_csv', ''),
            'HashtagsCSV': output_data.get('hashtags_csv', ''),
            'ThumbnailPath': output_data.get('thumbnail_path', '')
        }
        return self.update_task_status(sheet_url, row_number, updates)
    
    def mark_failed(self, sheet_url: str, row_number: int, error_message: str) -> bool:
        """Mark task as FAILED with error message"""
        updates = {
            'Status': self.config.STATUS_FAILED,
            'Notes': error_message[:100]  # Truncate long error messages
        }
        return self.update_task_status(sheet_url, row_number, updates)