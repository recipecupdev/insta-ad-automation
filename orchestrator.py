"""
Main orchestrator for RecipeCup Instagram automation.
Runs the full pipeline: Agents -> Media Generation -> Assembly -> Approval -> Publishing
"""

import os
import sys
import json
import argparse
from typing import Dict, Any, Optional
from dotenv import load_dotenv
import structlog

# Load environment variables
load_dotenv()

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

# Import agents
from agents.strategist import ContentStrategistAgent
from agents.copywriter import CopywriterAgent
from agents.art_director import ArtDirectorAgent

# Import media generation
from media_generation.video_gen import VideoGenerator
from media_generation.voiceover_gen import VoiceoverGenerator
from media_generation.assembler import VideoAssembler


class RecipeCupOrchestrator:
    """
    Main orchestrator for automated Instagram content generation.
    """
    
    def __init__(
        self,
        video_provider: str = "kling",
        voiceover_provider: str = "bhashini"
    ):
        """
        Initialize orchestrator.
        
        Args:
            video_provider: "kling" or "runway"
            voiceover_provider: "bhashini" or "google"
        """
        self.video_provider = video_provider
        self.voiceover_provider = voiceover_provider
        
        # Initialize agents
        self.strategist = ContentStrategistAgent()
        self.copywriter = CopywriterAgent()
        self.art_director = ArtDirectorAgent()
        
        # Initialize media generators
        self.video_gen = VideoGenerator(provider=video_provider)
        self.voiceover_gen = VoiceoverGenerator(provider=voiceover_provider)
        self.assembler = VideoAssembler()
        
        # Load configs
        self.brand_guidelines = self._load_json("config/brand_guidelines.json")
        self.city_config = self._load_json("config/city_config.json")
        self.language_config = self._load_json("config/language_config.json")
        
        logger.info(
            "orchestrator_initialized",
            video_provider=video_provider,
            voiceover_provider=voiceover_provider
        )
    
    def generate_reel(
        self,
        city: str,
        language: str,
        content_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate complete Instagram reel.
        
        Args:
            city: "bengaluru" or "delhi"
            language: "english", "hindi", or "kannada"
            content_type: Optional content type preference
            
        Returns:
            {
                "reel_path": "output/reels/final_reel_xxx.mp4",
                "caption": "...",
                "hashtags": [...],
                "cost": 0.145,
                "metadata": {...}
            }
        """
        logger.info(
            "pipeline_start",
            city=city,
            language=language,
            content_type=content_type
        )
        
        try:
            # Step 1: Content Strategy
            logger.info("step_1_strategist")
            chefs = self._load_chefs(city)
            content_brief = self.strategist.execute(
                city=city,
                language=language,
                content_type_preference=content_type,
                available_chefs=chefs
            )
            
            # Step 2: Copywriting
            logger.info("step_2_copywriter")
            copy = self.copywriter.execute(
                content_brief=content_brief,
                brand_guidelines=self.brand_guidelines,
                city_config=self.city_config[city],
                language_config=self.language_config
            )
            
            # Step 3: Art Direction
            logger.info("step_3_art_director")
            media_plan = self.art_director.execute(
                content_brief=content_brief,
                copy=copy
            )
            
            # Step 4: Video Generation
            logger.info("step_4_video_generation")
            if media_plan.get("use_existing_assets"):
                # Use chef-provided photo (cheaper)
                video_result = {"video_path": media_plan["asset_paths"][0], "cost": 0}
            else:
                # Generate AI video
                video_prompt = media_plan["media_prompts"][0]["prompt"]
                video_result = self.video_gen.generate_video(
                    prompt=video_prompt,
                    duration=content_brief["duration"]
                )
            
            # Step 5: Voiceover Generation
            logger.info("step_5_voiceover_generation")
            voiceover_result = self.voiceover_gen.generate_voiceover(
                text=copy["voiceover_script"],
                language=language
            )
            
            # Step 6: Assembly
            logger.info("step_6_assembly")
            final_reel = self.assembler.assemble_reel(
                video_path=video_result["video_path"],
                audio_path=voiceover_result["audio_path"],
                text_overlays=copy["text_overlays"]
            )
            
            # Calculate total cost
            total_cost = (
                video_result.get("cost", 0) +
                voiceover_result.get("cost", 0)
            )
            
            result = {
                "reel_path": final_reel["output_path"],
                "caption": copy["caption"],
                "hashtags": copy["hashtags"],
                "cost": total_cost,
                "metadata": {
                    "city": city,
                    "language": language,
                    "content_type": content_brief["content_type"],
                    "subject": content_brief["subject"],
                    "video_provider": self.video_provider,
                    "voiceover_provider": self.voiceover_provider,
                    "duration": final_reel["duration"],
                    "size_mb": final_reel["size_mb"]
                }
            }
            
            logger.info(
                "pipeline_success",
                reel_path=result["reel_path"],
                cost=total_cost,
                duration=final_reel["duration"]
            )
            
            # Save result to JSON
            self._save_result(result)
            
            return result
            
        except Exception as e:
            logger.error("pipeline_failed", error=str(e))
            raise
    
    def _load_json(self, filepath: str) -> Dict[str, Any]:
        """Load JSON configuration file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _load_chefs(self, city: str) -> list:
        """Load chef data for city."""
        chefs_data = self._load_json(f"data/chefs/{city}.json")
        return chefs_data.get("chefs", [])
    
    def _save_result(self, result: Dict[str, Any]):
        """Save result to JSON file."""
        output_dir = "output/results"
        os.makedirs(output_dir, exist_ok=True)
        
        import uuid
        result_id = str(uuid.uuid4())[:8]
        result_path = f"{output_dir}/result_{result_id}.json"
        
        with open(result_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        logger.info("result_saved", path=result_path)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="RecipeCup Instagram Automation")
    parser.add_argument("--city", required=True, choices=["bengaluru", "delhi"],
                       help="Target city")
    parser.add_argument("--language", required=True, choices=["english", "hindi", "kannada"],
                       help="Target language")
    parser.add_argument("--content-type", choices=["chef_spotlight", "dish_showcase", "customer_story"],
                       help="Content type (optional)")
    parser.add_argument("--video-provider", default="kling", choices=["kling", "runway"],
                       help="Video generation provider (default: kling)")
    parser.add_argument("--voiceover-provider", default="bhashini", choices=["bhashini", "google"],
                       help="Voiceover provider (default: bhashini)")
    
    args = parser.parse_args()
    
    # Initialize orchestrator
    orchestrator = RecipeCupOrchestrator(
        video_provider=args.video_provider,
        voiceover_provider=args.voiceover_provider
    )
    
    # Generate reel
    try:
        result = orchestrator.generate_reel(
            city=args.city,
            language=args.language,
            content_type=args.content_type
        )
        
        print("\n" + "="*80)
        print("✅ REEL GENERATED SUCCESSFULLY")
        print("="*80)
        print(f"\n📹 Reel: {result['reel_path']}")
        print(f"💰 Cost: ${result['cost']:.3f}")
        print(f"\n📝 Caption:\n{result['caption']}")
        print(f"\n🏷️  Hashtags:\n{' '.join(result['hashtags'])}")
        print("\n" + "="*80 + "\n")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
