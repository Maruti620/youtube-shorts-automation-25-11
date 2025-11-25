import logging
import subprocess
from pathlib import Path
from typing import List, Optional
from PIL import Image, ImageDraw, ImageFont
import math
import os
import shutil
from config import VideoConfig, PathConfig, AudioConfig, FFmpegConfig

class VideoBuilder:
    def __init__(self):
        self.config = VideoConfig()
        self.paths = PathConfig()
        self.audio_config = AudioConfig()
        self.ffmpeg_config = FFmpegConfig()
        self.logger = logging.getLogger(__name__)
        
        # Check FFmpeg availability
        self.ffmpeg_available = self._check_ffmpeg()
        if not self.ffmpeg_available:
            self.logger.warning("FFmpeg not found. Video creation will be limited.")
    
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
        
        self.logger.error("FFmpeg not found. Please install FFmpeg or update the path in config.py")
        return False
    
    def _run_ffmpeg(self, command: List[str]) -> bool:
        """Run FFmpeg command with the configured path"""
        try:
            # Replace 'ffmpeg' with the actual path in the command
            actual_command = []
            for part in command:
                if part == 'ffmpeg' and self.ffmpeg_config.FFMPEG_PATH != 'ffmpeg':
                    actual_command.append(self.ffmpeg_config.FFMPEG_PATH)
                elif part == 'ffprobe' and self.ffmpeg_config.FFPROBE_PATH != 'ffprobe':
                    actual_command.append(self.ffmpeg_config.FFPROBE_PATH)
                else:
                    actual_command.append(part)
            
            self.logger.debug(f"Running: {' '.join(actual_command)}")
            result = subprocess.run(actual_command, check=True, capture_output=True, timeout=60)
            return True
        except subprocess.TimeoutExpired:
            self.logger.error("FFmpeg command timed out")
            return False
        except subprocess.CalledProcessError as e:
            self.logger.error(f"FFmpeg command failed: {e.stderr.decode() if e.stderr else str(e)}")
            return False
        except Exception as e:
            self.logger.error(f"FFmpeg execution error: {e}")
            return False
    
    def create_text_overlay(self, text: str, output_path: Path) -> Path:
        """Create text overlay image with semi-transparent background"""
        width, height = self.config.RESOLUTION
        
        # Create transparent background
        image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Try to load font, fallback to default
        try:
            font_path = self.paths.FONTS_DIR / "Arial.ttf"
            if font_path.exists():
                font = ImageFont.truetype(str(font_path), self.config.FONT_SIZE)
            else:
                font = ImageFont.load_default()
                self.logger.warning("Using default font - consider adding fonts to fonts/ directory")
        except:
            font = ImageFont.load_default()
        
        # Wrap text
        lines = self._wrap_text(text, font, self.config.MAX_TEXT_WIDTH)
        
        # Calculate text block dimensions
        if hasattr(font, 'getbbox'):
            line_heights = [font.getbbox(line)[3] for line in lines]
            text_width = max(font.getbbox(line)[2] for line in lines)
        else:
            # Fallback for older Pillow versions
            line_heights = [font.getsize(line)[1] for line in lines]
            text_width = max(font.getsize(line)[0] for line in lines)
        
        total_height = sum(line_heights) + (len(lines) - 1) * 10
        
        # Calculate background rectangle
        padding = 40
        bg_x1 = (width - text_width) // 2 - padding
        bg_y1 = (height - total_height) // 2 - padding
        bg_x2 = bg_x1 + text_width + 2 * padding
        bg_y2 = bg_y1 + total_height + 2 * padding
        
        # Draw semi-transparent background
        draw.rectangle([bg_x1, bg_y1, bg_x2, bg_y2], fill=self.config.TEXT_BG_COLOR)
        
        # Draw text
        y = bg_y1 + padding
        for i, line in enumerate(lines):
            if hasattr(font, 'getbbox'):
                text_bbox = font.getbbox(line)
                line_width = text_bbox[2] - text_bbox[0]
            else:
                line_width = font.getsize(line)[0]
            
            x = (width - line_width) // 2
            draw.text((x, y), line, font=font, fill=self.config.TEXT_COLOR)
            y += line_heights[i] + 10
        
        image.save(output_path, 'PNG')
        return output_path
    
    def _wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        """Wrap text to fit within max width"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            if hasattr(font, 'getbbox'):
                bbox = font.getbbox(test_line)
                test_width = bbox[2] - bbox[0]
            else:
                test_width = font.getsize(test_line)[0]
            
            if test_width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    def process_audio(self, tts_file: Path, output_file: Path, duration: float) -> bool:
        """Process audio - simplified without complex FFmpeg dependencies"""
        try:
            if not self.ffmpeg_available:
                self.logger.warning("FFmpeg not available - using TTS audio directly")
                # Just copy the file
                shutil.copy2(tts_file, output_file)
                return True
            
            # Simple audio processing with FFmpeg
            bg_music = self._get_background_music()
            
            if bg_music:
                return self._simple_audio_mix(tts_file, bg_music, output_file, duration)
            else:
                # Just copy TTS audio with basic conversion if needed
                if tts_file.suffix.lower() != '.m4a':
                    cmd = [
                        'ffmpeg', '-i', str(tts_file),
                        '-c:a', 'aac',
                        '-y', str(output_file)
                    ]
                    return self._run_ffmpeg(cmd)
                else:
                    shutil.copy2(tts_file, output_file)
                    return True
                
        except Exception as e:
            self.logger.error(f"Audio processing failed: {e}")
            # Fallback: copy original file
            try:
                shutil.copy2(tts_file, output_file)
                return True
            except:
                return False
    
    def _get_background_music(self) -> Optional[Path]:
        """Get random background music file"""
        music_files = list(self.paths.MUSIC_DIR.glob("*.mp3")) + list(self.paths.MUSIC_DIR.glob("*.wav"))
        return music_files[0] if music_files else None
    
    def _simple_audio_mix(self, tts_file: Path, music_file: Path, output_file: Path, duration: float) -> bool:
        """Simple audio mixing with FFmpeg"""
        try:
            cmd = [
                'ffmpeg',
                '-i', str(tts_file),
                '-i', str(music_file),
                '-filter_complex', '[0:a]volume=1.0[a1];[1:a]volume=0.3,aloop=loop=-1:size=2e+09[a2];[a1][a2]amix=inputs=2:duration=first',
                '-t', str(duration),
                '-c:a', 'aac',
                '-y', str(output_file)
            ]
            return self._run_ffmpeg(cmd)
        except Exception as e:
            self.logger.error(f"Simple audio mixing failed: {e}")
            return False
    
    def create_video(self, images: List[Path], audio_file: Path, text: str, output_file: Path) -> bool:
        """Create final video with images and audio"""
        try:
            if not self.ffmpeg_available:
                self.logger.error("FFmpeg not available - cannot create video")
                return False
            
            # Create text overlay
            text_overlay = self.paths.TMP_DIR / "text_overlay.png"
            self.create_text_overlay(text, text_overlay)
            
            # Get audio duration
            audio_duration = self._get_audio_duration(audio_file)
            
            # Create simple slideshow video
            return self._create_simple_slideshow(images, text_overlay, audio_file, audio_duration, output_file)
            
        except Exception as e:
            self.logger.error(f"Video creation failed: {e}")
            return False
    
    def _create_simple_slideshow(self, images: List[Path], text_overlay: Path, 
                               audio_file: Path, duration: float, output_file: Path) -> bool:
        """Create simple slideshow video"""
        try:
            if len(images) == 0:
                self.logger.error("No images available for video")
                return False
            
            # Use first image for entire video (simpler approach)
            image_duration = duration
            
            # Step 1: Create video from image
            temp_video = self.paths.TMP_DIR / "temp_video.mp4"
            cmd1 = [
                'ffmpeg',
                '-loop', '1',
                '-i', str(images[0]),
                '-t', str(image_duration),
                '-vf', f'scale={self.config.RESOLUTION[0]}:{self.config.RESOLUTION[1]}:force_original_aspect_ratio=decrease,pad={self.config.RESOLUTION[0]}:{self.config.RESOLUTION[1]}:(ow-iw)/2:(oh-ih)/2:color=black',
                '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p',
                '-r', '25',
                '-y', str(temp_video)
            ]
            
            if not self._run_ffmpeg(cmd1):
                return False
            
            # Step 2: Add text overlay
            video_with_text = self.paths.TMP_DIR / "video_with_text.mp4"
            cmd2 = [
                'ffmpeg',
                '-i', str(temp_video),
                '-i', str(text_overlay),
                '-filter_complex', 'overlay=0:0',
                '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p',
                '-y', str(video_with_text)
            ]
            
            if not self._run_ffmpeg(cmd2):
                return False
            
            # Step 3: Add audio
            cmd3 = [
                'ffmpeg',
                '-i', str(video_with_text),
                '-i', str(audio_file),
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-shortest',
                '-y', str(output_file)
            ]
            
            return self._run_ffmpeg(cmd3)
            
        except Exception as e:
            self.logger.error(f"Simple slideshow creation failed: {e}")
            return False
    
    def _get_audio_duration(self, audio_file: Path) -> float:
        """Get audio duration using FFprobe"""
        try:
            cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(audio_file)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10, check=True)
            return float(result.stdout.strip())
        except:
            return self.config.MIN_DURATION