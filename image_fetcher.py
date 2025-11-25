import requests
import os
import logging
from typing import List, Optional
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random
from config import APIConfig, PathConfig

class ImageFetcher:
    def __init__(self):
        self.config = APIConfig()
        self.paths = PathConfig()
        self.logger = logging.getLogger(__name__)
        self.session = requests.Session()
    
    def download_image(self, url: str, filename: str) -> Optional[Path]:
        """Download image from URL"""
        try:
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                filepath = self.paths.IMAGES_DIR / filename
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                return filepath
        except Exception as e:
            self.logger.debug(f"Failed to download image {url}: {e}")
        return None
    
    def fetch_from_pexels(self, query: str, count: int = 3) -> List[Path]:
        """Fetch images from Pexels API"""
        images = []
        try:
            api_key = os.getenv('PEXELS_KEY')
            if not api_key:
                return images
            
            headers = {'Authorization': api_key}
            params = {'query': query, 'per_page': count, 'orientation': 'portrait'}
            
            response = self.session.get(
                self.config.IMAGE_APIS['pexels']['url'],
                headers=headers,
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                for i, photo in enumerate(data.get('photos', [])):
                    url = photo['src']['large']
                    filename = f"pexels_{query}_{i}.jpg"
                    image_path = self.download_image(url, filename)
                    if image_path:
                        images.append(image_path)
                        
        except Exception as e:
            self.logger.debug(f"Pexels API failed: {e}")
        
        return images
    
    def fetch_from_unsplash(self, query: str, count: int = 3) -> List[Path]:
        """Fetch images from Unsplash API"""
        images = []
        try:
            api_key = os.getenv('UNSPLASH_KEY')
            if not api_key:
                return images
            
            headers = {'Authorization': f'Client-ID {api_key}'}
            params = {'query': query, 'per_page': count, 'orientation': 'portrait'}
            
            response = self.session.get(
                self.config.IMAGE_APIS['unsplash']['url'],
                headers=headers,
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                for i, photo in enumerate(data.get('results', [])):
                    url = photo['urls']['regular']
                    filename = f"unsplash_{query}_{i}.jpg"
                    image_path = self.download_image(url, filename)
                    if image_path:
                        images.append(image_path)
                        
        except Exception as e:
            self.logger.debug(f"Unsplash API failed: {e}")
        
        return images
    
    def generate_ai_image(self, prompt: str, provider: str = "raphael") -> Optional[Path]:
        """Generate AI image using various providers"""
        try:
            if provider == "raphael":
                url = f"{self.config.IMAGE_APIS['raphael']['url']}?prompt={prompt}"
            elif provider == "mage":
                url = f"{self.config.IMAGE_APIS['mage']['url']}?prompt={prompt}"
            else:
                return None
            
            filename = f"ai_{provider}_{hash(prompt)}.jpg"
            return self.download_image(url, filename)
            
        except Exception as e:
            self.logger.debug(f"AI image generation failed ({provider}): {e}")
            return None
    
    def create_plain_background(self, text: str = "") -> Path:
        """Create a plain background image with Pillow"""
        width, height = 1280, 720
        
        # Generate random pleasant color
        colors = [
            (25, 25, 112),  # MidnightBlue
            (47, 79, 79),   # DarkSlateGray
            (139, 0, 139),  # DarkMagenta
            (0, 100, 0),    # DarkGreen
            (165, 42, 42),  # Brown
        ]
        
        bg_color = random.choice(colors)
        image = Image.new('RGB', (width, height), bg_color)
        
        # Add some simple geometric patterns
        draw = ImageDraw.Draw(image)
        for _ in range(5):
            x1 = random.randint(0, width)
            y1 = random.randint(0, height)
            x2 = x1 + random.randint(100, 300)
            y2 = y1 + random.randint(100, 300)
            color = (min(bg_color[0] + 30, 255), 
                    min(bg_color[1] + 30, 255), 
                    min(bg_color[2] + 30, 255))
            draw.rectangle([x1, y1, x2, y2], outline=color, width=5)
        
        filename = f"plain_bg_{hash(text)}.jpg"
        filepath = self.paths.IMAGES_DIR / filename
        image.save(filepath, quality=85)
        return filepath
    
    def get_images(self, text: str, existing_urls: List[str] = None, count: int = 3) -> List[Path]:
        """Get images from multiple sources with fallback"""
        images = []
        
        # First, try to download existing URLs
        if existing_urls:
            for url in existing_urls[:count]:
                filename = f"custom_{hash(url)}.jpg"
                image_path = self.download_image(url, filename)
                if image_path:
                    images.append(image_path)
        
        # If we have enough images, return
        if len(images) >= count:
            return images[:count]
        
        # Extract keywords for image search
        keywords = self._extract_keywords(text)
        query = keywords[0] if keywords else "inspiration"
        
        # Try Pexels
        if len(images) < count:
            pexels_images = self.fetch_from_pexels(query, count - len(images))
            images.extend(pexels_images)
        
        # Try Unsplash
        if len(images) < count:
            unsplash_images = self.fetch_from_unsplash(query, count - len(images))
            images.extend(unsplash_images)
        
        # Try AI generation as fallback
        if len(images) < count:
            ai_image = self.generate_ai_image(query)
            if ai_image:
                images.append(ai_image)
        
        # Final fallback: plain background
        if not images:
            images.append(self.create_plain_background(text))
        
        return images[:count]
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text for image search"""
        # Simple keyword extraction - in production, use NLP libraries
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        words = text.lower().split()
        keywords = [word for word in words if word not in stop_words and len(word) > 3]
        return keywords[:5]  # Return top 5 keywords