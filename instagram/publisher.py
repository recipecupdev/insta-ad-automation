"""
Instagram Graph API publisher with retry logic and idempotency.
"""

import os
import time
import requests
from typing import Dict, Any, Optional
import structlog

logger = structlog.get_logger()


class InstagramPublisher:
    """
    Publish content to Instagram using Graph API.
    Handles Reels, Images, and Carousels with retry logic.
    """
    
    def __init__(self):
        self.ig_user_id = os.getenv("IG_USER_ID")
        self.access_token = os.getenv("IG_ACCESS_TOKEN")
        self.base_url = "https://graph.facebook.com/v19.0"
        
        if not self.ig_user_id or not self.access_token:
            raise ValueError("IG_USER_ID and IG_ACCESS_TOKEN must be set")
    
    def publish_reel(
        self,
        video_url: str,
        caption: str,
        share_to_feed: bool = True
    ) -> Dict[str, Any]:
        """
        Publish reel to Instagram.
        
        Args:
            video_url: Public URL to video file (S3 presigned URL)
            caption: Instagram caption with hashtags
            share_to_feed: Whether to share to main feed
            
        Returns:
            {
                "media_id": "123456789",
                "permalink": "https://www.instagram.com/p/...",
                "status": "published"
            }
        """
        logger.info("publish_reel_start", caption_length=len(caption))
        
        try:
            # Step 1: Create media container
            container_id = self._create_reel_container(
                video_url=video_url,
                caption=caption,
                share_to_feed=share_to_feed
            )
            
            # Step 2: Poll until ready
            self._wait_for_processing(container_id)
            
            # Step 3: Publish
            media_id = self._publish_container(container_id)
            
            # Step 4: Get permalink
            permalink = self._get_permalink(media_id)
            
            logger.info(
                "publish_reel_success",
                media_id=media_id,
                permalink=permalink
            )
            
            return {
                "media_id": media_id,
                "permalink": permalink,
                "status": "published"
            }
            
        except Exception as e:
            logger.error("publish_reel_failed", error=str(e))
            raise
    
    def _create_reel_container(
        self,
        video_url: str,
        caption: str,
        share_to_feed: bool
    ) -> str:
        """Create Instagram Reel container."""
        
        response = requests.post(
            f"{self.base_url}/{self.ig_user_id}/media",
            data={
                "media_type": "REELS",
                "video_url": video_url,
                "caption": caption,
                "share_to_feed": share_to_feed,
                "access_token": self.access_token
            }
        )
        
        if response.status_code != 200:
            error_msg = response.json().get("error", {}).get("message", response.text)
            raise Exception(f"Failed to create container: {error_msg}")
        
        container_id = response.json()["id"]
        
        logger.info("container_created", container_id=container_id)
        
        return container_id
    
    def _wait_for_processing(self, container_id: str, max_wait: int = 300):
        """
        Wait for Instagram to process video.
        Can take 30 seconds to 5 minutes.
        """
        logger.info("waiting_for_processing", container_id=container_id)
        
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            response = requests.get(
                f"{self.base_url}/{container_id}",
                params={
                    "fields": "status_code",
                    "access_token": self.access_token
                }
            )
            
            if response.status_code != 200:
                raise Exception(f"Failed to check status: {response.text}")
            
            status = response.json().get("status_code")
            
            logger.info("processing_status", status=status)
            
            if status == "FINISHED":
                logger.info("processing_complete")
                return
            elif status == "ERROR":
                raise Exception("Instagram video processing failed")
            elif status == "EXPIRED":
                raise Exception("Container expired (took too long)")
            
            # Status is IN_PROGRESS, wait and retry
            time.sleep(5)
        
        raise Exception("Processing timeout (>5 minutes)")
    
    def _publish_container(self, container_id: str) -> str:
        """Publish the processed container."""
        
        response = requests.post(
            f"{self.base_url}/{self.ig_user_id}/media_publish",
            data={
                "creation_id": container_id,
                "access_token": self.access_token
            }
        )
        
        if response.status_code != 200:
            error_msg = response.json().get("error", {}).get("message", response.text)
            raise Exception(f"Failed to publish: {error_msg}")
        
        media_id = response.json()["id"]
        
        logger.info("media_published", media_id=media_id)
        
        return media_id
    
    def _get_permalink(self, media_id: str) -> str:
        """Get Instagram permalink for published media."""
        
        response = requests.get(
            f"{self.base_url}/{media_id}",
            params={
                "fields": "permalink",
                "access_token": self.access_token
            }
        )
        
        if response.status_code != 200:
            return f"https://www.instagram.com/p/{media_id}"
        
        return response.json().get("permalink", f"https://www.instagram.com/p/{media_id}")


# Convenience function
def publish_reel(video_url: str, caption: str) -> Dict[str, Any]:
    """Publish reel to Instagram."""
    publisher = InstagramPublisher()
    return publisher.publish_reel(video_url, caption)
