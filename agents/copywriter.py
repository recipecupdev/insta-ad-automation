"""
Copywriter Agent - Multi-lingual caption and voiceover generation.
Supports English, Hindi, and Kannada with native language generation.
"""

import json
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from agents.base_agent import BaseAgent
import structlog

logger = structlog.get_logger()


class TextOverlay(BaseModel):
    """Text overlay for video."""
    text: str
    timestamp: int = Field(description="Start time in seconds")
    duration: int = Field(description="Duration in seconds")
    position: str = Field(description="Position: top, center, bottom")


class InstagramCopy(BaseModel):
    """Structured output for copywriter."""
    caption: str = Field(description="Instagram caption (150-200 chars)")
    language: str = Field(description="Language used: english, hindi, or kannada")
    hashtags: List[str] = Field(description="10-15 hashtags")
    voiceover_script: str = Field(description="Voiceover script for reel (30-50 words)")
    text_overlays: List[TextOverlay] = Field(description="Text overlays for video")
    cta: str = Field(description="Call-to-action")


class CopywriterAgent(BaseAgent):
    """
    Multi-lingual copywriter that generates:
    - Instagram captions (Hindi, Kannada, English)
    - Voiceover scripts
    - Text overlays
    - Hashtags (mix of English and local language)
    """
    
    def __init__(self):
        super().__init__(model="gpt-4o-mini", temperature=0.7)
        
    def execute(
        self,
        content_brief: Dict[str, Any],
        brand_guidelines: Dict[str, Any],
        city_config: Dict[str, Any],
        language_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate copy in target language.
        
        Args:
            content_brief: Content strategy from strategist
            brand_guidelines: Brand voice and guidelines
            city_config: City-specific config (hashtags, etc.)
            language_config: Language-specific config
            
        Returns:
            Instagram copy as dictionary
        """
        language = content_brief["language"]
        city = content_brief["city"]
        
        logger.info(
            "copywriter_execute",
            language=language,
            city=city,
            content_type=content_brief["content_type"]
        )
        
        system_prompt = self._build_system_prompt(
            language=language,
            brand_guidelines=brand_guidelines,
            language_config=language_config
        )
        
        user_prompt = self._build_user_prompt(
            content_brief=content_brief,
            city_config=city_config
        )
        
        result = self._call_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_format=InstagramCopy
        )
        
        logger.info(
            "copywriter_success",
            language=result["language"],
            caption_length=len(result["caption"]),
            hashtag_count=len(result["hashtags"])
        )
        
        return result
    
    def _build_system_prompt(
        self,
        language: str,
        brand_guidelines: Dict[str, Any],
        language_config: Dict[str, Any]
    ) -> str:
        """Build system prompt with language-specific instructions."""
        
        brand_voice = brand_guidelines.get("brand_voice", {})
        messaging = brand_guidelines.get("messaging", {})
        
        language_meta = language_config["language_metadata"][language]
        common_phrases = language_config["common_phrases"]
        
        base_prompt = f"""You are a copywriter for RecipeCup's Instagram account.

BRAND VOICE:
- Tone: {brand_voice.get('tone', 'warm, authentic, community-focused')}
- Personality: {', '.join(brand_voice.get('personality', []))}
- Emphasize: {', '.join(messaging.get('always_emphasize', []))}
- Never say: {', '.join(messaging.get('forbidden_words', []))}

TARGET LANGUAGE: {language_meta['native_name']} ({language_meta['name']})
SCRIPT: {language_meta['script']}

LANGUAGE-SPECIFIC GUIDELINES:
"""
        
        if language == "hindi":
            base_prompt += """
- Write in Devanagari script (हिन्दी)
- Use natural, conversational Hindi (not formal/literary)
- Mix common English words naturally (e.g., "ऑर्डर", "शेफ", "रेटिंग")
- Use simple sentence structures
- Avoid Sanskrit-heavy vocabulary

COMMON PHRASES TO USE:
- Order now: अभी ऑर्डर करें
- Homemade food: घर का खाना
- Authentic taste: असली स्वाद
- Made with love: प्यार से बना
"""
        
        elif language == "kannada":
            base_prompt += """
- Write in Kannada script (ಕನ್ನಡ)
- Use everyday spoken Kannada
- Mix common English words naturally (e.g., "ಆರ್ಡರ್", "ಚೆಫ್", "ರೇಟಿಂಗ್")
- Keep sentences simple and clear
- Use Bangalore Kannada style (not literary Kannada)

COMMON PHRASES TO USE:
- Order now: ಈಗಲೇ ಆರ್ಡರ್ ಮಾಡಿ
- Homemade food: ಮನೆಯ ಅಡುಗೆ
- Authentic taste: ನಿಜವಾದ ರುಚಿ
- Made with love: ಪ್ರೀತಿಯಿಂದ ತಯಾರಿಸಲಾಗಿದೆ
"""
        
        else:
            base_prompt += """
- Write in clear, simple English
- Use Indian English style (natural for Indian audience)
- Avoid overly American/British phrases
- Keep it warm and conversational
"""
        
        base_prompt += """

CAPTION STRUCTURE:
Line 1: Hook (stop the scroll) - question, surprising fact, or emotional statement
Line 2-3: Story/details about chef or dish
Line 4: Call-to-action

RULES:
- Caption max 200 characters (Instagram truncates after 125 on feed)
- First line MUST hook attention
- Always include chef's name (builds personal connection)
- End with clear CTA
- Emoji usage: Minimal (1-2 max, food-related only)
- Hashtags: 10-15 total, mix English + local language
- Voiceover script: 30-50 words, matches caption language
- Text overlays: 2-3 max, high contrast, readable
"""
        
        return base_prompt
    
    def _build_user_prompt(
        self,
        content_brief: Dict[str, Any],
        city_config: Dict[str, Any]
    ) -> str:
        """Build user prompt with content details."""
        
        subject = content_brief["subject"]
        city = content_brief["city"]
        
        local_hashtags = city_config.get("hashtags", {}).get("local", [])
        regional_hashtags = city_config.get("hashtags", {}).get("regional", [])
        
        return f"""Generate Instagram copy for RecipeCup.

CONTENT BRIEF:
- Type: {content_brief['content_type']}
- City: {city}
- Language: {content_brief['language']}
- Format: {content_brief['format']}
- Hook: {content_brief['hook']}
- Angle: {content_brief['angle']}
- Target emotion: {content_brief['target_emotion']}

SUBJECT:
{json.dumps(subject, indent=2)}

CITY-SPECIFIC HASHTAGS (use 3-5):
{', '.join(local_hashtags[:5])}

REGIONAL HASHTAGS (use 2-3):
{', '.join(regional_hashtags[:3])}

ALWAYS INCLUDE:
#RecipeCup #HomemadeFood #VegetarianFood

Generate:
1. Caption (in target language, <200 chars)
2. Voiceover script (in target language, 30-50 words)
3. Text overlays (2-3 overlays with timing)
4. Hashtags (10-15 total)
5. CTA (in target language)

Make it authentic, engaging, and culturally appropriate for {city}.
"""
