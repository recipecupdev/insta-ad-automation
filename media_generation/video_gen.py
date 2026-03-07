"""
Video generation using Kling 3.0 (primary) or Runway Gen-3 Turbo (fallback).
"""

import os
import time
import requests
from typing import Dict, Any, Optional
import structlog

logger = structlog.get_logger()


class VideoGenerator:
    """
    Video generation with multiple provider support.
    Primary: Kling 3.0 (cheapest, 4K)
    Fallback: Runway Gen-3 Turbo (more reliable)
    """
    
    def __init__(self, provider: str = "kling"):
        """
        Initialize video generator.
        
        Args:
            provider: "kling" or "runway"
        """
        self.provider = provider
        
        if provider == "kling":
            self.api_key = os.getenv("KLING_API_KEY")
            self.base_url = "https://api.crazyrouter.com/v1/kling"  # Aggregator with discount
        elif provider == "runway":
            self.api_key = os.getenv("RUNWAY_API_KEY")
            self.base_url = "https://api.runwayml.com/v1"
        else:
            raise ValueError(f"Unknown provider: {provider}")
        
        if not self.api_key:
            raise ValueError(f"Missing API key for {provider}")
    
    def generate_video(
        self,
        prompt: str,
        duration: int = 5,
        resolution: str = "1080p",
        style: str = "cinematic"
    ) -> Dict[str, Any]:
        """
        Generate video from text prompt.
        
        Args:
            prompt: Text description of video
            duration: Duration in seconds (5-10)
            resolution: "720p", "1080p", or "4k"
            style: "cinematic", "documentary", "food_photography"
            
        Returns:
            {
                "video_url": "https://...",
                "video_path": "output/video_xxx.mp4",
                "cost": 0.145,
                "duration": 5,
                "provider": "kling"
            }
        """
        logger.info(
            "video_generation_start",
            provider=self.provider,
            duration=duration,
            resolution=resolution
        )
        
        if self.provider == "kling":
            return self._generate_kling(prompt, duration, resolution)
        elif self.provider == "runway":
            return self._generate_runway(prompt, duration, resolution)
    
    def _generate_kling(
        self,
        prompt: str,
        duration: int,
        resolution: str
    ) -> Dict[str, Any]:
        """Generate video using Kling 3.0 API."""
        
        # Enhance prompt for food content
        enhanced_prompt = self._enhance_food_prompt(prompt)
        
        # Create generation task
        response = requests.post(
            f"{self.base_url}/text-to-video",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            },
            json={
                "prompt": enhanced_prompt,
                "duration": duration,
                "resolution": resolution,
                "model": "kling-3.0",
                "aspect_ratio": "9:16"  # Instagram Reels
            }
        )
        
        if response.status_code != 200:
            logger.error("kling_api_error", error=response.text)
            raise Exception(f"Kling API error: {response.text}")
        
        task_id = response.json()["task_id"]
        
        # Poll for completion
        video_url = self._poll_kling_task(task_id)
        
        # Download video
        video_path = self._download_video(video_url, "kling")
        
        # Calculate cost
        cost = duration * 0.029  # $0.029/second
        
        logger.info(
            "video_generation_success",
            provider="kling",
            duration=duration,
            cost=cost,
            path=video_path
        )
        
        return {
            "video_url": video_url,
            "video_path": video_path,
            "cost": cost,
            "duration": duration,
            "provider": "kling",
            "resolution": resolution
        }
    
    def _generate_runway(
        self,
        prompt: str,
        duration: int,
        resolution: str
    ) -> Dict[str, Any]:
        """Generate video using Runway Gen-3 Turbo."""
        
        enhanced_prompt = self._enhance_food_prompt(prompt)
        
        response = requests.post(
            f"{self.base_url}/generations",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            },
            json={
                "prompt": enhanced_prompt,
                "duration": duration,
                "model": "gen3a_turbo",
                "aspect_ratio": "9:16"
            }
        )
        
        if response.status_code != 201:
            logger.error("runway_api_error", error=response.text)
            raise Exception(f"Runway API error: {response.text}")
        
        generation_id = response.json()["id"]
        
        # Poll for completion
        video_url = self._poll_runway_task(generation_id)
        
        # Download video
        video_path = self._download_video(video_url, "runway")
        
        # Calculate cost
        cost = duration * 0.05  # $0.05/second for Gen-3 Turbo
        
        logger.info(
            "video_generation_success",
            provider="runway",
            duration=duration,
            cost=cost,
            path=video_path
        )
        
        return {
            "video_url": video_url,
            "video_path": video_path,
            "cost": cost,
            "duration": duration,
            "provider": "runway",
            "resolution": resolution
        }
    
    def _enhance_food_prompt(self, prompt: str) -> str:
        """
        Enhance prompt for better food video generation.
        Add food-specific keywords for better results.
        """
        enhancements = [
            "4K quality",
            "natural lighting",
            "appetizing",
            "food photography style",
            "shallow depth of field"
        ]
        
        # Add enhancements if not already present
        enhanced = prompt
        for enhancement in enhancements:
            if enhancement.lower() not in prompt.lower():
                enhanced += f", {enhancement}"
        
        return enhanced
    
    def _poll_kling_task(self, task_id: str, max_wait: int = 180) -> str:
        """Poll Kling task until complete."""
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            response = requests.get(
                f"{self.base_url}/task/{task_id}",
                headers={"Authorization": f"Bearer {self.api_key}"}
            )
            
            if response.status_code != 200:
                raise Exception(f"Kling polling error: {response.text}")
            
            data = response.json()
            status = data["status"]
            
            if status == "completed":
                return data["video_url"]
            elif status == "failed":
                raise Exception(f"Kling generation failed: {data.get('error')}")
            
            time.sleep(5)
        
        raise Exception("Kling generation timeout")
    
    def _poll_runway_task(self, generation_id: str, max_wait: int = 180) -> str:
        """Poll Runway task until complete."""
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            response = requests.get(
                f"{self.base_url}/generations/{generation_id}",
                headers={"Authorization": f"Bearer {self.api_key}"}
            )
            
            if response.status_code != 200:
                raise Exception(f"Runway polling error: {response.text}")
            
            data = response.json()
            status = data["status"]
            
            if status == "succeeded":
                return data["output"][0]
            elif status == "failed":
                raise Exception(f"Runway generation failed: {data.get('failure_reason')}")
            
            time.sleep(5)
        
        raise Exception("Runway generation timeout")
    
    def _download_video(self, url: str, provider: str) -> str:
        """Download video from URL to local storage."""
        import uuid
        
        video_id = str(uuid.uuid4())[:8]
        output_dir = "output/videos"
        os.makedirs(output_dir, exist_ok=True)
        
        video_path = f"{output_dir}/{provider}_{video_id}.mp4"
        
        response = requests.get(url, stream=True)
        with open(video_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        logger.info("video_downloaded", path=video_path, provider=provider)
        
        return video_path


# Convenience functions
def generate_video_kling(prompt: str, duration: int = 5) -> Dict[str, Any]:
    """Generate video using Kling 3.0 (cheapest option)."""
    generator = VideoGenerator(provider="kling")
    return generator.generate_video(prompt, duration)


def generate_video_runway(prompt: str, duration: int = 5) -> Dict[str, Any]:
    """Generate video using Runway Gen-3 Turbo (more reliable)."""
    generator = VideoGenerator(provider="runway")
    return generator.generate_video(prompt, duration)
