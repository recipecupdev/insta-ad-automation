"""
Content Strategist Agent - Multi-lingual, city-aware content planning.
"""

import json
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from agents.base_agent import BaseAgent
import structlog

logger = structlog.get_logger()


class ContentBrief(BaseModel):
    """Structured output for content strategy."""
    content_type: str = Field(description="Type of content: chef_spotlight, dish_showcase, customer_story, bts, festival_special")
    city: str = Field(description="Target city: bengaluru or delhi")
    language: str = Field(description="Target language: english, hindi, or kannada")
    subject: Dict[str, Any] = Field(description="Subject details (chef or dish)")
    format: str = Field(description="Media format: reel, image, or carousel")
    angle: str = Field(description="Content angle/narrative")
    target_emotion: str = Field(description="Target emotion: inspiration, hunger, trust, curiosity")
    hook: str = Field(description="Attention-grabbing hook for first 3 seconds")
    duration: int = Field(description="Duration in seconds (for reels)")
    media_strategy: str = Field(description="Media strategy: ai_video, chef_photo, or ai_image")


class ContentStrategistAgent(BaseAgent):
    """
    Content strategist that decides what to post based on:
    - City and language preferences
    - Available chefs and dishes
    - Content calendar
    - Recent posts (avoid repetition)
    - Upcoming festivals
    """
    
    def __init__(self):
        super().__init__(model="gpt-4o-mini", temperature=0.8)
        
    def execute(
        self,
        city: str,
        language: str,
        content_type_preference: Optional[str] = None,
        available_chefs: Optional[List[Dict]] = None,
        available_dishes: Optional[List[Dict]] = None,
        recent_posts: Optional[List[Dict]] = None,
        festivals: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate content strategy.
        
        Args:
            city: Target city (bengaluru or delhi)
            language: Target language (english, hindi, kannada)
            content_type_preference: Preferred content type (optional)
            available_chefs: List of available chefs
            available_dishes: List of available dishes
            recent_posts: Recent posts to avoid repetition
            festivals: Upcoming festivals
            
        Returns:
            Content brief as dictionary
        """
        logger.info(
            "strategist_execute",
            city=city,
            language=language,
            content_type=content_type_preference
        )
        
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(
            city=city,
            language=language,
            content_type_preference=content_type_preference,
            available_chefs=available_chefs or [],
            available_dishes=available_dishes or [],
            recent_posts=recent_posts or [],
            festivals=festivals or []
        )
        
        result = self._call_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_format=ContentBrief
        )
        
        logger.info(
            "strategist_success",
            content_type=result["content_type"],
            subject=result["subject"]["name"],
            language=result["language"]
        )
        
        return result
    
    def _build_system_prompt(self) -> str:
        """Build system prompt for strategist."""
        return """You are a content strategist for RecipeCup, a food delivery platform in India.

CONTEXT:
- RecipeCup connects home chefs and cloud kitchens with customers
- Focus: Homemade vegetarian food
- Cities: Bengaluru (tech crowd, English/Kannada), Delhi (diverse, Hindi/English)
- Competitors: Zomato, Swiggy (but we emphasize homemade quality + support local chefs)

CONTENT TYPES:
1. chef_spotlight - Introduce a home chef (story, specialty, signature dish)
2. dish_showcase - Highlight a popular dish (close-up, ratings, chef name)
3. customer_story - Testimonial or review
4. behind_the_scenes - Chef cooking process, kitchen tour
5. festival_special - Themed content for festivals

LANGUAGE GUIDELINES:
- Bengaluru: 60% English, 30% Kannada, 10% Hindi
- Delhi: 70% Hindi, 30% English

MEDIA STRATEGY:
- Use "chef_photo" if chef has provided photos (cheaper, more authentic)
- Use "ai_video" for reels when no chef assets available
- Use "ai_image" for static posts when no chef photos

OUTPUT RULES:
- Don't feature the same chef twice in a row
- Prioritize chefs with ratings 4.5+
- Alternate between emotional (chef stories) and transactional (dish showcases)
- For festivals, create themed content
- Hook must be attention-grabbing (first 3 seconds matter)
- Duration: 5-10 seconds for reels (short attention spans)
"""
    
    def _build_user_prompt(
        self,
        city: str,
        language: str,
        content_type_preference: Optional[str],
        available_chefs: List[Dict],
        available_dishes: List[Dict],
        recent_posts: List[Dict],
        festivals: List[str]
    ) -> str:
        """Build user prompt with context."""
        
        chef_list = "\n".join([
            f"- {chef['name']} ({chef['specialty']}, {chef['rating']} stars, {chef['total_orders']} orders)"
            for chef in available_chefs[:5]
        ])
        
        dish_list = "\n".join([
            f"- {dish.get('name', 'N/A')} by {dish.get('chef_name', 'N/A')} ({dish.get('rating', 'N/A')} stars)"
            for dish in available_dishes[:5]
        ])
        
        recent_subjects = [post.get("subject", {}).get("name") for post in recent_posts[:5]]
        recent_list = ", ".join(filter(None, recent_subjects)) or "None"
        
        festival_list = ", ".join(festivals) if festivals else "None"
        
        return f"""Plan content for RecipeCup Instagram.

INPUTS:
- City: {city}
- Target language: {language}
- Content type preference: {content_type_preference or "Any"}
- Day: {self._get_day_of_week()}

AVAILABLE CHEFS:
{chef_list or "No chefs available"}

AVAILABLE DISHES:
{dish_list or "No dishes available"}

RECENT POSTS (avoid these subjects):
{recent_list}

UPCOMING FESTIVALS:
{festival_list}

Generate a content brief that:
1. Selects the best chef/dish to feature
2. Creates an attention-grabbing hook
3. Matches the city's language preference
4. Avoids repeating recent subjects
5. Leverages festivals if applicable
"""
    
    def _get_day_of_week(self) -> str:
        """Get current day of week."""
        from datetime import datetime
        return datetime.now().strftime("%A")
