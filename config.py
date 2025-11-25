import os
from dataclasses import dataclass
from typing import Dict, List
from pathlib import Path

@dataclass
class APIConfig:
    QUOTE_APIS = {
        "api_ninjas": {
            "url": "https://api.api-ninjas.com/v1/quotes",
            "headers": {"X-Api-Key": ""},
            "field": "quote"
        },
        "zenquotes": {
            "url": "https://zenquotes.io/api/random",
            "field": "q"
        },
        "quotable": {
            "url": "https://api.quotable.io/random",
            "field": "content"
        },
        "quotes_rest": {
            "url": "https://quotes.rest/qod",
            "field": "quote"
        },
        "motivational_spark": {
            "url": "https://motivational-spark-api.vercel.app/api/quotes",
            "field": "quote"
        }
    }
    
    IMAGE_APIS = {
        "pexels": {
            "url": "https://api.pexels.com/v1/search",
            "key_env": "PEXELS_KEY"
        },
        "unsplash": {
            "url": "https://api.unsplash.com/search/photos",
            "key_env": "UNSPLASH_KEY"
        },
        "puter": {
            "url": "https://puter.com/api/generate",
            "key_env": "PUTER_KEY"
        },
        "raphael": {
            "url": "https://raphael.app/api/generate"
        },
        "mage": {
            "url": "https://api.mage.space/generate"
        }
    }

@dataclass
class TTSConfig:
    VOICE_MAPPING = {
        "en": "en-US-AriaNeural",
        "hi": "hi-IN-SwaraNeural", 
        "kn": "kn-IN-ChitraNeural",
        "te": "te-IN-ShrutiNeural"
    }
    DEFAULT_VOICE = "en-US-AriaNeural"

@dataclass
class VideoConfig:
    RESOLUTION = (1280, 720)
    BACKGROUND_COLOR = (0, 0, 0)
    TEXT_COLOR = (255, 255, 255)
    TEXT_BG_COLOR = (0, 0, 0, 128)  # semi-transparent black
    FONT_SIZE = 48
    MAX_TEXT_WIDTH = 1000
    MIN_DURATION = 20

@dataclass
class AudioConfig:
    SAMPLE_RATE = 22050
    DENOISE_FILTERS = [
        "highpass=f=80",
        "lowpass=f=8000"
    ]
    LOUDNORM_PARAMS = "loudnorm=I=-16:TP=-1.5:LRA=11"
    DUCKING_FILTER = """
        [1]acompressor=threshold=0.089:ratio=2:attack=50:release=200[bg];
        [0][bg]amix=inputs=2:weights=1 0.3
    """

@dataclass
class PathConfig:
    BASE_DIR = Path(__file__).parent
    FONTS_DIR = BASE_DIR / "fonts"
    MUSIC_DIR = BASE_DIR / "music" 
    IMAGES_DIR = BASE_DIR / "images"
    TMP_DIR = BASE_DIR / "tmp"
    OUTPUT_DIR = BASE_DIR / "output"
    
    def setup_directories(self):
        """Create necessary directories"""
        for directory in [self.FONTS_DIR, self.MUSIC_DIR, self.IMAGES_DIR, 
                         self.TMP_DIR, self.OUTPUT_DIR]:
            directory.mkdir(exist_ok=True)

@dataclass
class SheetsConfig:
    SCOPE = ['https://spreadsheets.google.com/feeds',
             'https://www.googleapis.com/auth/drive']
    STATUS_PENDING = "PENDING"
    STATUS_IN_PROGRESS = "IN_PROGRESS" 
    STATUS_DONE = "DONE"
    STATUS_FAILED = "FAILED"

@dataclass
class FFmpegConfig:
    # Set the path to your FFmpeg executable here
    FFMPEG_PATH = r"C:\Users\marut\updated_video_generator\ffmpeg\bin\ffmpeg.exe"  # Update this path
    FFPROBE_PATH = r"C:\Users\marut\updated_video_generator\ffmpeg\bin\ffprobe.exe"  # Update this path