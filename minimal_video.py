import subprocess
import logging
from pathlib import Path

def create_minimal_video(image_path: Path, audio_path: Path, output_path: Path, duration: float = 20.0):
    """Create a minimal video using FFmpeg"""
    logger = logging.getLogger(__name__)
    
    try:
        # Simple one-liner FFmpeg command
        cmd = [
            'ffmpeg',
            '-loop', '1',
            '-i', str(image_path),
            '-i', str(audio_path),
            '-c:v', 'libx264',
            '-t', str(duration),
            '-c:a', 'aac',
            '-pix_fmt', 'yuv420p',
            '-shortest',
            '-y', str(output_path)
        ]
        
        logger.info(f"Creating video with command: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            logger.info(f"✅ Video created: {output_path}")
            return True
        else:
            logger.error(f"❌ FFmpeg failed: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"❌ Video creation error: {e}")
        return False

# Test function
def test_video_creation():
    """Test video creation with the files from simple_demo"""
    from simple_demo import setup_directories, test_imports
    from api_fetcher import QuoteFetcher
    from image_fetcher import ImageFetcher
    from tts_edge import TTSGenerator
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    print("🎬 Testing Minimal Video Creation...")
    
    setup_directories()
    
    try:
        # Get a quote
        fetcher = QuoteFetcher()
        quote = fetcher.fetch_quote()
        
        if not quote:
            quote = {"text": "Test quote for video creation.", "author": "Test"}
        
        # Get TTS
        tts = TTSGenerator()
        audio_file = tts.generate_tts(quote['text'])
        
        if not audio_file:
            logger.error("TTS failed")
            return False
        
        # Get image
        image_fetcher = ImageFetcher()
        images = image_fetcher.get_images(quote['text'], count=1)
        
        if not images:
            logger.error("No images found")
            return False
        
        # Create video
        output_file = Path("output/test_video.mp4")
        success = create_minimal_video(images[0], audio_file, output_file)
        
        if success:
            print(f"🎉 Success! Video created: {output_file}")
        else:
            print("❌ Video creation failed")
            
        return success
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
        return False

if __name__ == "__main__":
    test_video_creation()