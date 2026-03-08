"""
Voiceover generation using Bhashini TTS (FREE, Indian government).
Fallback to Google Cloud TTS if needed.
"""

import os
import base64
import requests
from typing import Dict, Any, Optional
import structlog

logger = structlog.get_logger()


class VoiceoverGenerator:
    """
    Multi-lingual voiceover generation.
    Primary: Bhashini TTS (FREE, authentic Indian accents)
    Fallback: Google Cloud TTS (paid, better quality)
    """
    
    def __init__(self, provider: str = "bhashini"):
        """
        Initialize voiceover generator.
        
        Args:
            provider: "bhashini" or "google"
        """
        self.provider = provider
        
        if provider == "bhashini":
            self.api_key = os.getenv("BHASHINI_API_KEY")
            self.user_id = os.getenv("BHASHINI_USER_ID")
            self.base_url = "https://dhruva-api.bhashini.gov.in/services/inference/pipeline"
        elif provider == "google":
            # Google Cloud TTS requires service account JSON
            self.credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
            if not self.credentials_path:
                raise ValueError("GOOGLE_APPLICATION_CREDENTIALS not set")
        else:
            raise ValueError(f"Unknown provider: {provider}")
    
    def generate_voiceover(
        self,
        text: str,
        language: str = "hindi",
        gender: str = "female"
    ) -> Dict[str, Any]:
        """
        Generate voiceover from text.
        
        Args:
            text: Text to convert to speech
            language: "hindi", "kannada", or "english"
            gender: "male" or "female"
            
        Returns:
            {
                "audio_path": "output/audio_xxx.mp3",
                "cost": 0.0,
                "duration": 5.2,
                "provider": "bhashini",
                "language": "hindi"
            }
        """
        logger.info(
            "voiceover_generation_start",
            provider=self.provider,
            language=language,
            text_length=len(text)
        )
        
        if self.provider == "bhashini":
            return self._generate_bhashini(text, language, gender)
        elif self.provider == "google":
            return self._generate_google(text, language, gender)
    
    def _generate_bhashini(
        self,
        text: str,
        language: str,
        gender: str
    ) -> Dict[str, Any]:
        """Generate voiceover using Bhashini (FREE)."""
        
        # Map language codes
        lang_map = {
            "hindi": "hi",
            "kannada": "kn",
            "english": "en"
        }
        lang_code = lang_map.get(language, "hi")
        
        # Get pipeline ID for TTS
        pipeline_id = self._get_bhashini_pipeline_id(lang_code)
        
        # Generate speech
        response = requests.post(
            self.base_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            },
            json={
                "pipelineTasks": [{
                    "taskType": "tts",
                    "config": {
                        "language": {
                            "sourceLanguage": lang_code
                        },
                        "gender": gender
                    }
                }],
                "pipelineRequestConfig": {
                    "pipelineId": pipeline_id
                },
                "inputData": {
                    "input": [{
                        "source": text
                    }]
                }
            }
        )
        
        if response.status_code != 200:
            logger.error("bhashini_api_error", error=response.text)
            raise Exception(f"Bhashini API error: {response.text}")
        
        # Extract audio data (base64 encoded)
        audio_base64 = response.json()["pipelineResponse"][0]["audio"][0]["audioContent"]
        audio_bytes = base64.b64decode(audio_base64)
        
        # Save audio file
        audio_path = self._save_audio(audio_bytes, "bhashini", language)
        
        # Get duration (approximate from text length)
        duration = self._estimate_duration(text)
        
        logger.info(
            "voiceover_generation_success",
            provider="bhashini",
            language=language,
            cost=0.0,
            duration=duration,
            path=audio_path
        )
        
        return {
            "audio_path": audio_path,
            "cost": 0.0,  # FREE!
            "duration": duration,
            "provider": "bhashini",
            "language": language
        }
    
    def _generate_google(
        self,
        text: str,
        language: str,
        gender: str
    ) -> Dict[str, Any]:
        """Generate voiceover using Google Cloud TTS."""
        from google.cloud import texttospeech
        
        client = texttospeech.TextToSpeechClient()
        
        # Map language codes
        lang_map = {
            "hindi": "hi-IN",
            "kannada": "kn-IN",
            "english": "en-IN"
        }
        lang_code = lang_map.get(language, "hi-IN")
        
        # Select voice
        voice_map = {
            "hindi": {
                "male": "hi-IN-Wavenet-D",
                "female": "hi-IN-Wavenet-A"
            },
            "kannada": {
                "male": "kn-IN-Wavenet-B",
                "female": "kn-IN-Wavenet-A"
            },
            "english": {
                "male": "en-IN-Wavenet-D",
                "female": "en-IN-Wavenet-A"
            }
        }
        voice_name = voice_map.get(language, {}).get(gender, "hi-IN-Wavenet-A")
        
        synthesis_input = texttospeech.SynthesisInput(text=text)
        voice = texttospeech.VoiceSelectionParams(
            language_code=lang_code,
            name=voice_name
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3
        )
        
        response = client.synthesize_speech(
            input=synthesis_input,
            voice=voice,
            audio_config=audio_config
        )
        
        # Save audio file
        audio_path = self._save_audio(response.audio_content, "google", language)
        
        # Calculate cost
        char_count = len(text)
        cost = (char_count / 1000) * 0.016  # $0.016 per 1k chars
        
        # Get duration
        duration = self._estimate_duration(text)
        
        logger.info(
            "voiceover_generation_success",
            provider="google",
            language=language,
            cost=cost,
            duration=duration,
            path=audio_path
        )
        
        return {
            "audio_path": audio_path,
            "cost": cost,
            "duration": duration,
            "provider": "google",
            "language": language
        }
    
    def _get_bhashini_pipeline_id(self, lang_code: str) -> str:
        """
        Get Bhashini pipeline ID for TTS.
        These are pre-configured pipelines for each language.
        """
        # These IDs are examples - get real ones from Bhashini portal
        pipeline_ids = {
            "hi": "64392f96daac500b55c543cd",  # Hindi TTS
            "kn": "64392f96daac500b55c543ce",  # Kannada TTS
            "en": "64392f96daac500b55c543cf"   # English TTS
        }
        return pipeline_ids.get(lang_code, pipeline_ids["hi"])
    
    def _save_audio(self, audio_bytes: bytes, provider: str, language: str) -> str:
        """Save audio bytes to file."""
        import uuid
        
        audio_id = str(uuid.uuid4())[:8]
        output_dir = "output/audio"
        os.makedirs(output_dir, exist_ok=True)
        
        audio_path = f"{output_dir}/{provider}_{language}_{audio_id}.mp3"
        
        with open(audio_path, 'wb') as f:
            f.write(audio_bytes)
        
        logger.info("audio_saved", path=audio_path, provider=provider)
        
        return audio_path
    
    def _estimate_duration(self, text: str) -> float:
        """
        Estimate audio duration from text length.
        Average speaking rate: ~150 words/minute = 2.5 words/second
        """
        word_count = len(text.split())
        duration = word_count / 2.5
        return round(duration, 1)


# Convenience functions
def generate_voiceover_bhashini(
    text: str,
    language: str = "hindi",
    gender: str = "female"
) -> Dict[str, Any]:
    """Generate voiceover using Bhashini (FREE)."""
    generator = VoiceoverGenerator(provider="bhashini")
    return generator.generate_voiceover(text, language, gender)


def generate_voiceover_google(
    text: str,
    language: str = "hindi",
    gender: str = "female"
) -> Dict[str, Any]:
    """Generate voiceover using Google Cloud TTS (paid)."""
    generator = VoiceoverGenerator(provider="google")
    return generator.generate_voiceover(text, language, gender)
