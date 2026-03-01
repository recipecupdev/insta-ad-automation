"""
Art Director Agent - Media planning and prompt generation for AI content.
"""

import json
from typing import Dict, Any, List
from pydantic import BaseModel, Field
from agents.base_agent import BaseAgent
import structlog

logger = structlog.get_logger()


class MediaPrompt(BaseModel):
    """Single media generation prompt."""
    type: str = Field(description="Media type: video or image")
    prompt: str = Field(description="Detailed prompt for AI generation")
    duration: int = Field(default=5, description="Duration in seconds (for video)")
    style: str = Field(description="Visual style: cinematic, documentary, food_photography")


class TextOverlaySpec(BaseModel):
    """Text overlay specification."""
    text: str
    font: str = Field(default="Poppins Bold")
    color: str = Field(default="#FFFFFF")
    position: str = Field(description="Position: top_center, center, bottom_center")
    timestamp: int = Field(description="Start time in seconds")
    duration: int = Field(description="Duration in seconds")


class MediaPlan(BaseModel):
    """Structured output for art director."""
    media_type: str = Field(description="Media type: video, image, or carousel")
    media_prompts: List[MediaPrompt] = Field(description="AI generation prompts")
    text_overlays: List[TextOverlaySpec] = Field(description="Text overlay specifications")
    background_music: str = Field(description="Music mood: upbeat, calm, traditional, none")
    color_grading: str = Field(description="Color grading: warm, vibrant, natural")
    use_existing_assets: bool = Field(default=False, description="Whether to use chef-provided photos")
    asset_paths: List[str] = Field(default_factory=list, description="Paths to existing assets")


class ArtDirectorAgent(BaseAgent):
    """
    Art director that plans media generation:
    - Decides whether to use chef photos or AI generation
    - Creates detailed prompts for AI video/image generation
    - Plans text overlays and visual style
    """
    
    def __init__(self):
        super().__init__(model="gpt-4o-mini", temperature=0.8)
        
    def execute(
        self,
        content_brief: Dict[str, Any],
        copy: Dict[str, Any],
        chef_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate media plan.
        
        Args:
            content_brief: Content strategy from strategist
            copy: Copy from copywriter (for text overlays)
            chef_data: Chef data (to check for existing assets)
            
        Returns:
            Media plan as dictionary
        """
        logger.info(
            "art_director_execute",
            media_strategy=content_brief["media_strategy"],
            format=content_brief["format"]
        )
        
        if content_brief["media_strategy"] == "chef_photo" and chef_data:
            return self._plan_with_existing_assets(
                content_brief=content_brief,
                copy=copy,
                chef_data=chef_data
            )
        else:
            return self._plan_with_ai_generation(
                content_brief=content_brief,
                copy=copy
            )
    
    def _plan_with_existing_assets(
        self,
        content_brief: Dict[str, Any],
        copy: Dict[str, Any],
        chef_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Use existing chef photos instead of AI generation."""
        
        asset_paths = chef_data.get("asset_paths", {})
        
        logger.info(
            "art_director_using_existing_assets",
            chef=chef_data.get("name"),
            has_photos=chef_data.get("has_photos", False)
        )
        
        return {
            "media_type": "image",
            "media_prompts": [],
            "text_overlays": [
                {
                    "text": overlay["text"],
                    "font": "Poppins Bold",
                    "color": "#FFFFFF",
                    "position": overlay["position"] + "_center",
                    "timestamp": overlay["timestamp"],
                    "duration": overlay["duration"]
                }
                for overlay in copy["text_overlays"]
            ],
            "background_music": "none",
            "color_grading": "natural",
            "use_existing_assets": True,
            "asset_paths": [
                asset_paths.get("profile", ""),
                *asset_paths.get("dishes", [])
            ]
        }
    
    def _plan_with_ai_generation(
        self,
        content_brief: Dict[str, Any],
        copy: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate media plan with AI content generation."""
        
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(
            content_brief=content_brief,
            copy=copy
        )
        
        result = self._call_llm(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_format=MediaPlan
        )
        
        logger.info(
            "art_director_success",
            media_type=result["media_type"],
            prompt_count=len(result["media_prompts"]),
            overlay_count=len(result["text_overlays"])
        )
        
        return result
    
    def _build_system_prompt(self) -> str:
        """Build system prompt for art director."""
        return """You are an art director for RecipeCup's Instagram content.

CONTEXT:
- RecipeCup is a food delivery platform (home chefs + cloud kitchens)
- Content must look authentic, not overly polished
- Target audience: vegetarian food lovers in Bengaluru and Delhi

PROMPT ENGINEERING GUIDELINES (for AI video/image generation):

For FOOD CLOSE-UPS:
"Close-up shot of {dish_name}, steam rising, garnished with {garnish}, placed on a {surface}, natural lighting, shallow depth of field, food photography style, appetizing, vibrant colors, 4K quality"

For CHEF COOKING:
"Indian home kitchen, chef stirring a pot on stove, wearing apron, warm lighting, documentary style, authentic, candid moment, focus on hands and food, blurred background"

For DISH SHOWCASE (Reel):
"Cinematic shot of {dish_name} being served, slow motion, steam rising, garnished with fresh herbs, placed on wooden table, natural window lighting, food videography, 4K quality, appetizing presentation"

For PLATING SHOTS:
"Top-down view of {dish_name} beautifully plated, colorful garnishes, traditional Indian serving dish, natural lighting, food photography, vibrant colors, Instagram-worthy"

RULES:
- Focus on food, not people's faces (avoid uncanny valley in AI generation)
- Emphasize freshness, colors, garnishes for vegetarian food
- Avoid generic prompts like "delicious food" - be specific
- Text overlays: minimal (2-3 max), high contrast, readable
- Background music should match content emotion
- For Indian food, mention specific dishes and garnishes
- Keep video duration 5-10 seconds (short attention spans)
"""
    
    def _build_user_prompt(
        self,
        content_brief: Dict[str, Any],
        copy: Dict[str, Any]
    ) -> str:
        """Build user prompt with content details."""
        
        subject = content_brief["subject"]
        
        return f"""Plan media generation for RecipeCup Instagram post.

CONTENT BRIEF:
- Type: {content_brief['content_type']}
- Format: {content_brief['format']}
- Duration: {content_brief['duration']} seconds
- Target emotion: {content_brief['target_emotion']}
- Angle: {content_brief['angle']}

SUBJECT:
{json.dumps(subject, indent=2)}

VOICEOVER SCRIPT:
{copy['voiceover_script']}

TEXT OVERLAYS (from copywriter):
{json.dumps(copy['text_overlays'], indent=2)}

Generate a media plan that:
1. Creates detailed AI generation prompts (be specific about dish, garnishes, plating)
2. Plans text overlays with exact timing and positioning
3. Selects appropriate background music mood
4. Chooses color grading that enhances food appeal

For food content, emphasize:
- Vibrant colors (vegetables, spices, garnishes)
- Steam and freshness indicators
- Traditional Indian serving styles
- Natural lighting (not studio-lit)
- Appetizing presentation
"""
