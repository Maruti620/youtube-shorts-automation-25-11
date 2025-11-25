import logging
from typing import Dict, List, Optional
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json
from config import VideoConfig, PathConfig

class SEOGenerator:
    def __init__(self):
        self.config = VideoConfig()
        self.paths = PathConfig()
        self.logger = logging.getLogger(__name__)
    
    def generate_title(self, text: str, language: str = "en") -> str:
        """Generate SEO-optimized title"""
        # Extract main keywords
        keywords = self._extract_keywords(text)
        
        # Language-specific templates
        templates = {
            "en": [
                f"Inspirational Quote: {keywords[0] if keywords else 'Motivation'}",
                f"Powerful {keywords[0] if keywords else 'Life'} Quote You Need To Hear",
                f"Daily Motivation: {text[:40]}...",
            ],
            "hi": [
                f"प्रेरणादायक उद्धरण: {keywords[0] if keywords else 'जीवन'}",
                f"शक्तिशाली {keywords[0] if keywords else 'सफलता'} उद्धरण",
            ],
            "kn": [
                f"ಪ್ರೇರಣಾದಾಯಕ ಉಲ್ಲೇಖ: {keywords[0] if keywords else 'ಜೀವನ'}",
                f"ಶಕ್ತಿಶಾಲಿ {keywords[0] if keywords else 'ಯಶಸ್ಸು'} ಉಲ್ಲೇಖ",
            ],
            "te": [
                f"ప్రేరణాదాయకమైన కోట్: {keywords[0] if keywords else 'జీవితం'}",
                f"శక్తివంతమైన {keywords[0] if keywords else 'విజయం'} కోట్",
            ]
        }
        
        template = templates.get(language, templates["en"])
        title = template[0]  # Use first template
        
        # Ensure title length is optimal
        if len(title) > 70:
            title = title[:67] + "..."
        
        return title
    
    def generate_description(self, text: str, author: str, language: str = "en") -> str:
        """Generate SEO-optimized description"""
        # Language-specific CTAs and templates
        ctas = {
            "en": [
                "💫 Like and subscribe for daily inspiration!",
                "🔔 Turn on notifications for more motivational content!",
                "⭐ Share this with someone who needs motivation today!",
            ],
            "hi": [
                "💫 रोज़ाना प्रेरणा के लिए लाइक और सब्सक्राइब करें!",
                "🔔 और प्रेरणादायक कंटेंट के लिए नोटिफिकेशन चालू करें!",
            ],
            "kn": [
                "💫 ದೈನಂದಿನ ಪ್ರೇರಣೆಗಾಗಿ ಲೈಕ್ ಮಾಡಿ ಮತ್ತು ಸಬ್ಸ್ಕ್ರೈಬ್ ಮಾಡಿ!",
                "🔔 ಹೆಚ್ಚಿನ ಪ್ರೇರಣಾತ್ಮಕ ಕಂಟೆಂಟ್ಗಾಗಿ ನೋಟಿಫಿಕೇಷನ್ಗಳನ್ನು ಆನ್ ಮಾಡಿ!",
            ],
            "te": [
                "💫 రోజువారీ ప్రేరణ కోసం లైక్ మరియు సబ్స్క్రైబ్ చేయండి!",
                "🔔 మరిన్ని ప్రేరణాత్మక కంటెంట్ కోసం నోటిఫికేషన్లను ఆన్ చేయండి!",
            ]
        }
        
        language_ctas = ctas.get(language, ctas["en"])
        
        description = f'"{text}" - {author}\n\n'
        description += f"{language_ctas[0]}\n"
        description += f"{language_ctas[1]}\n\n"
        description += "#motivation #inspiration #quotes"
        
        # Ensure optimal length
        if len(description) > 400:
            description = description[:397] + "..."
        elif len(description) < 200:
            description += "\n" + "Daily motivational quotes and inspirational content to boost your day."
        
        return description
    
    def generate_tags(self, text: str, language: str = "en") -> List[str]:
        """Generate relevant tags"""
        base_tags = {
            "en": ["motivation", "inspiration", "quotes", "success", "life", "positive", "mindset"],
            "hi": ["प्रेरणा", "मोटिवेशन", "उद्धरण", "सफलता", "जीवन", "सकारात्मक"],
            "kn": ["ಪ್ರೇರಣೆ", "ಮೋಟಿವೇಶನ್", "ಉಲ್ಲೇಖಗಳು", "ಯಶಸ್ಸು", "ಜೀವನ", "ಸಕಾರಾತ್ಮಕ"],
            "te": ["ప్రేరణ", "మోటివేషన్", "కోట్స్", "విజయం", "జీవితం", "సకారాత్మక"]
        }
        
        tags = base_tags.get(language, base_tags["en"])
        keywords = self._extract_keywords(text)
        
        # Add content-specific tags
        tags.extend(keywords[:8])  # Add up to 8 content-specific tags
        
        return tags[:15]  # Limit to 15 tags
    
    def generate_hashtags(self, text: str, language: str = "en") -> List[str]:
        """Generate relevant hashtags"""
        base_hashtags = {
            "en": ["#motivation", "#inspiration", "#quotes", "#success", "#mindset"],
            "hi": ["#प्रेरणा", "#मोटिवेशन", "#उद्धरण", "#सफलता", "#जीवन"],
            "kn": ["#ಪ್ರೇರಣೆ", "#ಮೋಟಿವೇಶನ್", "#ಉಲ್ಲೇಖಗಳು", "#ಯಶಸ್ಸು", "#ಜೀವನ"],
            "te": ["#ప్రేరణ", "#మోటివేషన్", "#కోట్స్", "#విజయం", "#జీవితం"]
        }
        
        hashtags = base_hashtags.get(language, base_hashtags["en"])
        keywords = self._extract_keywords(text)
        
        # Add content-specific hashtags
        for keyword in keywords[:5]:
            hashtag = f"#{keyword}"
            if len(hashtag) <= 20:  # Reasonable hashtag length
                hashtags.append(hashtag)
        
        return hashtags[:10]  # Limit to 10 hashtags
    
    def create_thumbnail(self, text: str, output_path: Path) -> Path:
        """Create custom thumbnail image"""
        width, height = 1280, 720
        
        # Create background
        image = Image.new('RGB', (width, height), (41, 128, 185))  # Nice blue
        draw = ImageDraw.Draw(image)
        
        # Add gradient effect
        for y in range(height):
            alpha = y / height
            color = (
                int(41 * (1 - alpha) + 25 * alpha),
                int(128 * (1 - alpha) + 25 * alpha),
                int(185 * (1 - alpha) + 25 * alpha)
            )
            draw.line([(0, y), (width, y)], fill=color)
        
        # Load font
        try:
            title_font = ImageFont.truetype(str(self.paths.FONTS_DIR / "Arial_Bold.ttf"), 64)
            subtitle_font = ImageFont.truetype(str(self.paths.FONTS_DIR / "Arial.ttf"), 36)
        except:
            try:
                title_font = ImageFont.load_default()
                subtitle_font = ImageFont.load_default()
            except:
                title_font = None
                subtitle_font = None
        
        # Add main text (truncated if too long)
        display_text = text[:50] + "..." if len(text) > 50 else text
        if title_font:
            text_bbox = draw.textbbox((0, 0), display_text, font=title_font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            
            x = (width - text_width) // 2
            y = (height - text_height) // 2 - 50
            
            # Text shadow
            draw.text((x+3, y+3), display_text, font=title_font, fill=(0, 0, 0, 128))
            # Main text
            draw.text((x, y), display_text, font=title_font, fill=(255, 255, 255))
        
        # Add subtitle
        if subtitle_font:
            subtitle = "Inspirational Quote"
            sub_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
            sub_width = sub_bbox[2] - sub_bbox[0]
            
            sub_x = (width - sub_width) // 2
            sub_y = y + text_height + 20
            
            draw.text((sub_x, sub_y), subtitle, font=subtitle_font, fill=(255, 255, 255))
        
        image.save(output_path, 'PNG', quality=95)
        return output_path
    
    def generate_subtitles(self, text: str, audio_duration: float, output_path: Path) -> Path:
        """Generate SRT subtitle file"""
        # Simple subtitle with text displayed throughout
        srt_content = f"""1
00:00:00,000 --> {self._format_timestamp(audio_duration)}
{text}
"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(srt_content)
        
        return output_path
    
    def generate_metadata(self, video_data: Dict, output_path: Path) -> Path:
        """Generate JSON metadata file"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(video_data, f, indent=2, ensure_ascii=False)
        
        return output_path
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract keywords from text"""
        stop_words = {
            'en': {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'},
            'hi': {'और', 'से', 'को', 'में', 'तक', 'पर', 'है', 'था', 'थे'},
            'kn': {'ಮತ್ತು', 'ಇಂದ', 'ಗೆ', 'ಅದರ', 'ಇದು', 'ಆಗಿದೆ', 'ಇವೆ'},
            'te': {'మరియు', 'నుండి', 'కు', 'లో', 'వరకు', 'పై', 'ఉంది', 'ఉన్నాయి'}
        }
        
        words = text.lower().split()
        # Simple language detection (could be improved)
        lang = 'en'
        for word in words[:5]:
            if any(ord(c) > 127 for c in word):
                if any(c in ['ं', 'ो', 'ा', 'ी'] for c in word):  # Hindi characters
                    lang = 'hi'
                elif any(c in ['ಾ', 'ಿ', 'ೀ', 'ು'] for c in word):  # Kannada characters
                    lang = 'kn'
                elif any(c in ['ా', 'ి', 'ీ', 'ు'] for c in word):  # Telugu characters
                    lang = 'te'
        
        keywords = [word for word in words 
                   if word not in stop_words.get(lang, stop_words['en']) 
                   and len(word) > 2]
        
        return list(dict.fromkeys(keywords))[:10]  # Remove duplicates, limit to 10
    
    def _format_timestamp(self, seconds: float) -> str:
        """Format seconds to SRT timestamp"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"