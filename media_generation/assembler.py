"""
Video assembly using FFmpeg.
Combines video, audio, and text overlays into final reel.
"""

import os
import subprocess
from typing import Dict, Any, List
import structlog

logger = structlog.get_logger()


class VideoAssembler:
    """
    Assemble final reel from components using FFmpeg.
    """
    
    def __init__(self):
        # Check if FFmpeg is installed
        try:
            subprocess.run(
                ["ffmpeg", "-version"],
                capture_output=True,
                check=True
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise Exception("FFmpeg not installed. Install with: brew install ffmpeg")
    
    def assemble_reel(
        self,
        video_path: str,
        audio_path: str,
        text_overlays: List[Dict[str, Any]],
        output_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Assemble final reel.
        
        Args:
            video_path: Path to video file
            audio_path: Path to audio file
            text_overlays: List of text overlays with timing
                [
                    {
                        "text": "4.9 ⭐",
                        "position": "top_center",
                        "timestamp": 0,
                        "duration": 2,
                        "font": "Poppins-Bold",
                        "color": "#FFFFFF"
                    }
                ]
            output_path: Optional output path
            
        Returns:
            {
                "output_path": "output/final_reel_xxx.mp4",
                "duration": 5.2,
                "size_mb": 2.4
            }
        """
        logger.info(
            "assembly_start",
            video=video_path,
            audio=audio_path,
            overlay_count=len(text_overlays)
        )
        
        if not output_path:
            import uuid
            reel_id = str(uuid.uuid4())[:8]
            output_dir = "output/reels"
            os.makedirs(output_dir, exist_ok=True)
            output_path = f"{output_dir}/final_reel_{reel_id}.mp4"
        
        # Step 1: Add audio to video
        temp_with_audio = output_path.replace(".mp4", "_temp_audio.mp4")
        self._add_audio(video_path, audio_path, temp_with_audio)
        
        # Step 2: Add text overlays
        if text_overlays:
            self._add_text_overlays(temp_with_audio, text_overlays, output_path)
            os.remove(temp_with_audio)
        else:
            os.rename(temp_with_audio, output_path)
        
        # Get file info
        duration = self._get_duration(output_path)
        size_mb = os.path.getsize(output_path) / (1024 * 1024)
        
        logger.info(
            "assembly_success",
            output=output_path,
            duration=duration,
            size_mb=round(size_mb, 2)
        )
        
        return {
            "output_path": output_path,
            "duration": duration,
            "size_mb": round(size_mb, 2)
        }
    
    def _add_audio(self, video_path: str, audio_path: str, output_path: str):
        """Add audio to video."""
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-i", audio_path,
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",  # Match shortest input duration
            "-y",  # Overwrite output
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error("ffmpeg_audio_error", error=result.stderr)
            raise Exception(f"FFmpeg audio error: {result.stderr}")
    
    def _add_text_overlays(
        self,
        input_path: str,
        overlays: List[Dict[str, Any]],
        output_path: str
    ):
        """Add text overlays to video."""
        
        # Build drawtext filters
        filters = []
        for overlay in overlays:
            text = overlay["text"]
            position = overlay.get("position", "top_center")
            timestamp = overlay.get("timestamp", 0)
            duration = overlay.get("duration", 3)
            color = overlay.get("color", "#FFFFFF")
            font_size = overlay.get("font_size", 60)
            
            # Map position to FFmpeg coordinates
            x, y = self._get_position_coords(position)
            
            # Escape special characters in text
            text_escaped = text.replace("'", "\\'").replace(":", "\\:")
            
            # Build drawtext filter
            filter_str = (
                f"drawtext=text='{text_escaped}'"
                f":fontfile=/System/Library/Fonts/Helvetica.ttc"
                f":fontsize={font_size}"
                f":fontcolor={color}"
                f":x={x}:y={y}"
                f":enable='between(t,{timestamp},{timestamp + duration})'"
                f":borderw=2:bordercolor=black"  # Add border for readability
            )
            filters.append(filter_str)
        
        # Combine filters
        filter_complex = ",".join(filters)
        
        cmd = [
            "ffmpeg",
            "-i", input_path,
            "-vf", filter_complex,
            "-c:a", "copy",
            "-y",
            output_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            logger.error("ffmpeg_text_error", error=result.stderr)
            raise Exception(f"FFmpeg text overlay error: {result.stderr}")
    
    def _get_position_coords(self, position: str) -> tuple:
        """
        Map position name to FFmpeg coordinates.
        
        Positions:
        - top_center: (w-text_w)/2, 100
        - center: (w-text_w)/2, (h-text_h)/2
        - bottom_center: (w-text_w)/2, h-text_h-100
        """
        position_map = {
            "top": ("(w-text_w)/2", "100"),
            "top_center": ("(w-text_w)/2", "100"),
            "center": ("(w-text_w)/2", "(h-text_h)/2"),
            "bottom": ("(w-text_w)/2", "h-text_h-100"),
            "bottom_center": ("(w-text_w)/2", "h-text_h-100")
        }
        return position_map.get(position, position_map["top_center"])
    
    def _get_duration(self, video_path: str) -> float:
        """Get video duration using ffprobe."""
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            video_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            return 0.0
        
        try:
            return float(result.stdout.strip())
        except ValueError:
            return 0.0


# Convenience function
def assemble_reel(
    video_path: str,
    audio_path: str,
    text_overlays: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """Assemble final reel from components."""
    assembler = VideoAssembler()
    return assembler.assemble_reel(video_path, audio_path, text_overlays)
