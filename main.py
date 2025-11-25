import logging
import os
import sys
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime
import traceback
from dotenv import load_dotenv

from config import PathConfig
from api_fetcher import QuoteFetcher
from image_fetcher import ImageFetcher
from tts_edge import TTSGenerator
from video_builder import VideoBuilder
from seo import SEOGenerator

# Load environment variables
load_dotenv()

class YouTubeShortsAutomation:
    def __init__(self):
        self.paths = PathConfig()
        self.paths.setup_directories()
        
        self.setup_logging()
        
        # Initialize components
        self.quote_fetcher = QuoteFetcher()
        self.image_fetcher = ImageFetcher()
        self.tts = TTSGenerator()
        self.video_builder = VideoBuilder()
        self.seo = SEOGenerator()
        
        # Initialize sheets helper only if credentials exist
        self.sheets = None
        self.sheet_url = os.getenv('GOOGLE_SHEETS_URL')
        
        if Path("credentials.json").exists():
            try:
                from sheets_helper import SheetsHelper
                self.sheets = SheetsHelper()
                self.logger.info("Google Sheets integration initialized")
            except Exception as e:
                self.logger.error(f"Google Sheets initialization failed: {e}")
        else:
            self.logger.warning("credentials.json not found - Google Sheets disabled")
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_file = self.paths.OUTPUT_DIR / f"automation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def check_sheet_connection(self):
        """Check if we can connect to the sheet and find tasks"""
        if not self.sheets or not self.sheet_url:
            self.logger.error("Sheets not configured properly")
            return False
        
        try:
            tasks = self.sheets.get_pending_tasks(self.sheet_url)
            self.logger.info(f"Found {len(tasks)} pending tasks")
            
            if tasks:
                for task in tasks[:5]:  # Show first 5 tasks
                    task_id = task.get('ID', 'Unknown')
                    text_preview = task.get('Text/API_Name', '')[:50]
                    self.logger.info(f"  - Task {task_id}: {text_preview}...")
                return True
            else:
                self.logger.warning("No pending tasks found")
                return False
                
        except Exception as e:
            self.logger.error(f"Error checking sheet: {e}")
            return False
    
    def create_demo_task(self) -> Dict:
        """Create a demo task for testing without Google Sheets"""
        quote_data = self.quote_fetcher.fetch_quote()
        
        if not quote_data:
            # Fallback quote if APIs fail
            quote_data = {
                'text': 'The only way to do great work is to love what you do. - Steve Jobs',
                'author': 'Steve Jobs',
                'source': 'fallback'
            }
        
        return {
            'ID': 'demo_001',
            'Language': 'en',
            'SourceType': 'api',
            'Text/API_Name': quote_data['text'],
            'API_Params': quote_data['author'],
            'ImageURLs': '',
            'Voice': '',
            'MusicPreference': '',
            'DurationSec': '25',
            'Status': 'PENDING',
            'UsedByAPI': '',
            'OutputFile': '',
            'Notes': '',
            'Title': '',
            'Description': '',
            'TagsCSV': '',
            'HashtagsCSV': '',
            'ThumbnailPath': '',
            'row_number': 1
        }
    
    def process_task(self, task: Dict, sheet_url: str = None) -> bool:
        """Process a single task"""
        task_id = task.get('ID', 'unknown')
        
        self.logger.info(f"Processing task {task_id}")
        
        try:
            # Mark as in progress if using sheets
            if self.sheets and sheet_url and 'row_number' in task:
                used_api = not task.get('Text/API_Name')
                self.sheets.mark_in_progress(sheet_url, task['row_number'], used_api)
            
            # Step 1: Get quote content
            if task.get('Text/API_Name'):
                # Use text from sheet
                text = task['Text/API_Name']
                author = task.get('API_Params', 'Unknown')
                source = 'sheet'
            else:
                # Try to fetch from APIs
                quote_data = self.quote_fetcher.fetch_quote()
                if quote_data:
                    text = quote_data['text']
                    author = quote_data['author']
                    source = quote_data['source']
                else:
                    raise Exception("No quote content available")
            
            language = task.get('Language', 'en').lower()
            
            self.logger.info(f"Using {source} quote: {text[:50]}...")
            
            # Step 2: Generate TTS
            self.logger.info("Generating TTS audio...")
            tts_file = self.tts.generate_tts(text, language)
            if not tts_file:
                raise Exception("TTS generation failed")
            
            # Step 3: Get images
            self.logger.info("Fetching images...")
            existing_urls = []
            if task.get('ImageURLs'):
                existing_urls = task['ImageURLs'].split(',')
            
            images = self.image_fetcher.get_images(text, existing_urls, count=3)
            self.logger.info(f"Acquired {len(images)} images")
            
            # Step 4: Process audio
            self.logger.info("Processing audio...")
            audio_duration = self.tts.get_audio_duration(tts_file)
            sheet_duration = float(task.get('DurationSec', 0))
            final_duration = max(audio_duration, sheet_duration, 20.0)
            
            processed_audio = self.paths.TMP_DIR / "processed_audio.m4a"
            success = self.video_builder.process_audio(tts_file, processed_audio, final_duration)
            if not success:
                self.logger.warning("Audio processing had issues, continuing with basic audio")
                processed_audio = tts_file
            
            # Step 5: Create video
            self.logger.info("Creating video...")
            output_filename = f"shorts_{task_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
            output_file = self.paths.OUTPUT_DIR / output_filename
            
            success = self.video_builder.create_video(images, processed_audio, text, output_file)
            if not success:
                raise Exception("Video creation failed")
            
            # Step 6: Generate SEO assets
            self.logger.info("Generating SEO assets...")
            title = self.seo.generate_title(text, language)
            description = self.seo.generate_description(text, author, language)
            tags = self.seo.generate_tags(text, language)
            hashtags = self.seo.generate_hashtags(text, language)
            
            # Create thumbnail
            thumbnail_filename = f"{output_filename}_thumb.png"
            thumbnail_path = self.paths.OUTPUT_DIR / thumbnail_filename
            self.seo.create_thumbnail(text, thumbnail_path)
            
            # Generate subtitles
            subtitle_path = self.paths.OUTPUT_DIR / f"{output_filename}.srt"
            self.seo.generate_subtitles(text, final_duration, subtitle_path)
            
            # Generate metadata
            metadata = {
                'task_id': task_id,
                'title': title,
                'description': description,
                'tags': tags,
                'hashtags': hashtags,
                'duration': final_duration,
                'language': language,
                'quote_text': text,
                'quote_author': author,
                'created_at': datetime.now().isoformat(),
                'output_file': str(output_file),
                'thumbnail': str(thumbnail_path),
                'subtitles': str(subtitle_path)
            }
            
            metadata_path = self.paths.OUTPUT_DIR / f"{output_filename}.json"
            self.seo.generate_metadata(metadata, metadata_path)
            
            # Update Google Sheets if available
            if self.sheets and sheet_url and 'row_number' in task:
                output_data = {
                    'output_file': str(output_file),
                    'title': title,
                    'description': description,
                    'tags_csv': ','.join(tags),
                    'hashtags_csv': ','.join(hashtags),
                    'thumbnail_path': str(thumbnail_path)
                }
                self.sheets.mark_completed(sheet_url, task['row_number'], output_data)
            
            # Log success
            self.logger.info(f"SUCCESS - Processed task {task_id}")
            self.logger.info(f"OUTPUT - File: {output_file}")
            self.logger.info(f"THUMBNAIL - {thumbnail_path}")
            self.logger.info(f"METADATA - {metadata_path}")
            
            # Print success message
            print("\n" + "="*50)
            print("VIDEO CREATION SUCCESSFUL!")
            print("="*50)
            print(f"Title: {title}")
            print(f"Description: {description[:100]}...")
            print(f"Tags: {', '.join(tags[:5])}...")
            print(f"Output: {output_file}")
            print("="*50)
            
            return True
            
        except Exception as e:
            self.logger.error(f"FAILED - Task {task_id}: {e}")
            self.logger.error(traceback.format_exc())
            
            # Update Google Sheets on failure
            if self.sheets and sheet_url and 'row_number' in task:
                self.sheets.mark_failed(sheet_url, task['row_number'], str(e))
            
            return False
    
    def run_with_sheets(self):
        """Run automation with Google Sheets"""
        if not self.sheets:
            self.logger.error("Google Sheets not initialized")
            return
        
        if not self.sheet_url:
            self.logger.error("GOOGLE_SHEETS_URL not set in .env file")
            return
        
        self.logger.info("Starting YouTube Shorts Automation with Google Sheets")
        
        # Check sheet connection first
        if not self.check_sheet_connection():
            self.logger.error("Cannot proceed - no pending tasks found")
            print("\n❌ No pending tasks found. Please:")
            print("1. Run: python debug_sheet.py to check current status")
            print("2. Run: python reset_sheet.py to reset tasks to PENDING")
            print("3. Or run: python setup_sample_data.py to add new tasks")
            return
        
        try:
            # Get pending tasks
            tasks = self.sheets.get_pending_tasks(self.sheet_url)
            
            # Process tasks
            max_tasks = int(os.getenv('MAX_TASKS', '5'))
            processed = 0
            
            for task in tasks[:max_tasks]:
                if self.process_task(task, self.sheet_url):
                    processed += 1
            
            self.logger.info(f"Completed processing {processed} tasks")
            
        except Exception as e:
            self.logger.error(f"Automation failed: {e}")
            self.logger.error(traceback.format_exc())
    
    def run_demo(self):
        """Run in demo mode without Google Sheets"""
        self.logger.info("Starting YouTube Shorts Automation in DEMO MODE")
        
        try:
            # Create and process demo task
            demo_task = self.create_demo_task()
            success = self.process_task(demo_task)
            
            if success:
                self.logger.info("DEMO - Completed successfully!")
                print("\nDemo completed! Check the 'output' folder for your video.")
            else:
                self.logger.error("DEMO - Failed")
                
        except Exception as e:
            self.logger.error(f"Demo failed: {e}")
            self.logger.error(traceback.format_exc())

def main():
    """Main entry point"""
    automation = YouTubeShortsAutomation()
    
    # Check if we should run with Google Sheets
    if automation.sheets and automation.sheet_url:
        print("Starting with Google Sheets integration...")
        automation.run_with_sheets()
    else:
        print("Running in DEMO MODE...")
        if not automation.sheets:
            print("- Google Sheets credentials not found (credentials.json)")
        if not automation.sheet_url:
            print("- GOOGLE_SHEETS_URL not set in .env file")
        print()
        automation.run_demo()

if __name__ == "__main__":
    main()