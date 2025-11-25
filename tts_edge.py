import edge_tts
import asyncio
import os
import logging
import subprocess
import shutil
from pathlib import Path
from typing import Optional, List  # Added List import here
from config import TTSConfig, PathConfig, AudioConfig, FFmpegConfig

class TTSGenerator:
    def __init__(self):
        self.config = TTSConfig()
        self.paths = PathConfig()
        self.audio_config = AudioConfig()
        self.ffmpeg_config = FFmpegConfig()
        self.logger = logging.getLogger(__name__)
        self.ffmpeg_available = self._check_ffmpeg()
    
    def _check_ffmpeg(self) -> bool:
        """Check if FFmpeg is available at the specified path"""
        # First try the configured path
        if os.path.exists(self.ffmpeg_config.FFMPEG_PATH):
            self.logger.info(f"FFmpeg found at: {self.ffmpeg_config.FFMPEG_PATH}")
            return True
        
        # Then try system PATH
        try:
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                self.logger.info("FFmpeg found in system PATH")
                self.ffmpeg_config.FFMPEG_PATH = 'ffmpeg'
                self.ffmpeg_config.FFPROBE_PATH = 'ffprobe'
                return True
        except:
            pass
        
        self.logger.warning("FFmpeg not found. Some features will be limited.")
        return False
    
    def _run_ffmpeg(self, command: List[str]) -> bool:
        """Run FFmpeg command with the configured path"""
        try:
            # Replace 'ffmpeg' with the actual path in the command
            actual_command = []
            for part in command:
                if part == 'ffmpeg' and self.ffmpeg_config.FFMPEG_PATH != 'ffmpeg':
                    actual_command.append(self.ffmpeg_config.FFMPEG_PATH)
                else:
                    actual_command.append(part)
            
            result = subprocess.run(actual_command, check=True, capture_output=True, timeout=30)
            return True
        except Exception as e:
            self.logger.warning(f"FFmpeg command failed: {e}")
            return False
    
    def get_voice_for_language(self, language: str) -> str:
        """Get appropriate voice for language"""
        return self.config.VOICE_MAPPING.get(language, self.config.DEFAULT_VOICE)
    
    async def generate_tts_async(self, text: str, voice: str, output_file: Path) -> bool:
        """Generate TTS audio asynchronously"""
        try:
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(str(output_file))
            return True
        except Exception as e:
            self.logger.error(f"TTS generation failed: {e}")
            return False
    
    def generate_tts(self, text: str, language: str = "en") -> Optional[Path]:
        """Generate TTS audio with proper error handling"""
        try:
            voice = self.get_voice_for_language(language)
            output_file = self.paths.TMP_DIR / f"tts_{hash(text)}.mp3"
            
            # Run async function
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            success = loop.run_until_complete(
                self.generate_tts_async(text, voice, output_file)
            )
            loop.close()
            
            if success and output_file.exists():
                self.logger.info(f"TTS generated successfully: {output_file}")
                return output_file  # Use MP3 directly
            else:
                self.logger.error("TTS generation failed - no output file")
                return None
                
        except Exception as e:
            self.logger.error(f"TTS processing failed: {e}")
            return None
    
    def get_audio_duration(self, audio_file: Path) -> float:
        """Get duration of audio file in seconds"""
        try:
            if not self.ffmpeg_available:
                self.logger.warning("FFmpeg not available, using default duration")
                return 20.0
            
            cmd = [
                'ffprobe' if self.ffmpeg_config.FFMPEG_PATH == 'ffmpeg' else self.ffmpeg_config.FFPROBE_PATH,
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(audio_file)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10, check=True)
            return float(result.stdout.strip())
            
        except Exception as e:
            self.logger.warning(f"Failed to get audio duration, using default: {e}")
            return 20.0