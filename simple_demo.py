import logging
import os
import sys
from pathlib import Path
from datetime import datetime

# Set up basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def setup_directories():
    """Create necessary directories"""
    directories = ['fonts', 'music', 'images', 'tmp', 'output']
    for dir_name in directories:
        Path(dir_name).mkdir(exist_ok=True)
    print("✓ Directories created")

def test_imports():
    """Test if we can import all required modules"""
    try:
        from api_fetcher import QuoteFetcher
        print("✓ QuoteFetcher imported")
        
        from image_fetcher import ImageFetcher
        print("✓ ImageFetcher imported")
        
        from tts_edge import TTSGenerator
        print("✓ TTSGenerator imported")
        
        from seo import SEOGenerator
        print("✓ SEOGenerator imported")
        
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def simple_demo():
    """Run a simple demo without video creation"""
    print("🚀 Starting Simple Demo...")
    
    setup_directories()
    
    if not test_imports():
        print("❌ Import test failed")
        return
    
    try:
        # Test quote fetching
        from api_fetcher import QuoteFetcher
        fetcher = QuoteFetcher()
        quote = fetcher.fetch_quote()
        
        if quote:
            print(f"✓ Quote fetched: {quote['text'][:50]}...")
            
            # Test TTS
            from tts_edge import TTSGenerator
            tts = TTSGenerator()
            audio_file = tts.generate_tts(quote['text'])
            
            if audio_file and audio_file.exists():
                print(f"✓ TTS audio created: {audio_file}")
            else:
                print("✗ TTS failed")
                
            # Test SEO generation
            from seo import SEOGenerator
            seo = SEOGenerator()
            title = seo.generate_title(quote['text'])
            description = seo.generate_description(quote['text'], quote['author'])
            
            print(f"✓ SEO Title: {title}")
            print(f"✓ SEO Description: {description[:80]}...")
            
            # Test image fetching
            from image_fetcher import ImageFetcher
            image_fetcher = ImageFetcher()
            images = image_fetcher.get_images(quote['text'], count=1)
            
            if images:
                print(f"✓ Images fetched: {len(images)}")
            else:
                print("✗ Image fetching failed")
                
            print("\n🎉 Demo completed successfully!")
            print("Note: Video creation requires FFmpeg to be installed.")
            
        else:
            print("✗ Could not fetch quote")
            
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    simple_demo()