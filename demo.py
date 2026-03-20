"""
Demo script to test the system without API keys.
Shows what the output would look like.
"""

import json
from typing import Dict, Any


def demo_strategist(city: str, language: str) -> Dict[str, Any]:
    """Demo content strategist output."""
    if city == "delhi" and language == "hindi":
        return {
            "content_type": "chef_spotlight",
            "city": "delhi",
            "language": "hindi",
            "subject": {
                "type": "chef",
                "id": "chef_del_001",
                "name": "Sunita Verma",
                "key_details": ["10 years cooking", "Punjabi specialist", "4.9 rating", "780 orders"]
            },
            "format": "reel",
            "angle": "Third-generation cook from Old Delhi with grandmother's chole recipe",
            "target_emotion": "inspiration",
            "hook": "Meet the chef who learned from her grandmother in Old Delhi",
            "duration": 5,
            "media_strategy": "ai_video"
        }
    elif city == "bengaluru" and language == "kannada":
        return {
            "content_type": "dish_showcase",
            "city": "bengaluru",
            "language": "kannada",
            "subject": {
                "type": "dish",
                "name": "Bisi Bele Bath",
                "chef_name": "Lakshmi Rao",
                "rating": 4.8,
                "order_count": 450
            },
            "format": "reel",
            "angle": "Traditional Karnataka comfort food with 50-year-old recipe",
            "target_emotion": "hunger",
            "hook": "This Bisi Bele Bath has 450+ orders",
            "duration": 5,
            "media_strategy": "ai_video"
        }
    else:  # bengaluru, english
        return {
            "content_type": "chef_spotlight",
            "city": "bengaluru",
            "language": "english",
            "subject": {
                "type": "chef",
                "id": "chef_blr_001",
                "name": "Lakshmi Rao",
                "key_details": ["8 years cooking", "Karnataka specialist", "4.8 rating"]
            },
            "format": "reel",
            "angle": "Former software engineer turned home chef",
            "target_emotion": "inspiration",
            "hook": "Meet the software engineer who became a home chef",
            "duration": 5,
            "media_strategy": "ai_video"
        }


def demo_copywriter(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Demo copywriter output."""
    if brief["language"] == "hindi":
        return {
            "caption": "सुनीता से मिलें, दिल्ली की एक होम शेफ जो पुरानी दिल्ली से हैं। तीसरी पीढ़ी की कुक, उनके छोले की रेसिपी उनकी दादी की है।\n\nआज ही उनका स्पेशल छोले भटूरे ऑर्डर करें।\n\nअभी ऑर्डर करें RecipeCup पर 🏠",
            "language": "hindi",
            "hashtags": [
                "#RecipeCup",
                "#DelhiFood",
                "#GharKaKhana",
                "#PunjabiFood",
                "#DelhiFoodie",
                "#HomemadeFood",
                "#VegetarianFood",
                "#DelhiEats",
                "#IndianFood",
                "#HomeChef"
            ],
            "voiceover_script": "सुनीता वर्मा दिल्ली की एक होम शेफ हैं जो अपनी दादी की रेसिपी से छोले बनाती हैं। चार घंटे धीमी आंच पर पकाने से मिलता है परफेक्ट टेक्सचर।",
            "text_overlays": [
                {"text": "4.9 ⭐", "timestamp": 0, "duration": 2, "position": "top"},
                {"text": "780+ ऑर्डर्स", "timestamp": 2, "duration": 3, "position": "bottom"}
            ],
            "cta": "अभी ऑर्डर करें RecipeCup पर"
        }
    elif brief["language"] == "kannada":
        return {
            "caption": "ಲಕ್ಷ್ಮಿ ಅವರನ್ನು ಭೇಟಿಯಾಗಿ, ಬೆಂಗಳೂರಿನ ಹೋಮ್ ಚೆಫ್ ಕರ್ನಾಟಕ ಪಾಕಪದ್ಧತಿಯಲ್ಲಿ ಪರಿಣತರು। ಅವರು ತಮ್ಮ ಅಜ್ಜಿಯ 50 ವರ್ಷಗಳ ಹಳೆಯ ಸಾಂಬಾರ್ ಪುಡಿ ಬಳಸುತ್ತಾರೆ।\n\nಇಂದು ಅವರ ವಿಶೇಷ ಬಿಸಿ ಬೇಳೆ ಭಾತ್ ಆರ್ಡರ್ ಮಾಡಿ.\n\nಈಗಲೇ RecipeCup ನಲ್ಲಿ ಆರ್ಡರ್ ಮಾಡಿ 🏠",
            "language": "kannada",
            "hashtags": [
                "#RecipeCup",
                "#BengaluruFood",
                "#ಮನೆಯಅಡುಗೆ",
                "#KarnatakaFood",
                "#BangaloreFoodie",
                "#HomemadeFood",
                "#VegetarianFood",
                "#BengaluruEats",
                "#IndianFood",
                "#HomeChef"
            ],
            "voiceover_script": "ಲಕ್ಷ್ಮಿ ರಾವ್ ಬೆಂಗಳೂರಿನ ಹೋಮ್ ಚೆಫ್. ಅವರ ಬಿಸಿ ಬೇಳೆ ಭಾತ್ 450 ಆರ್ಡರ್ಸ್ ಮತ್ತು 4.8 ರೇಟಿಂಗ್ ಹೊಂದಿದೆ.",
            "text_overlays": [
                {"text": "4.8 ⭐", "timestamp": 0, "duration": 2, "position": "top"},
                {"text": "450+ ಆರ್ಡರ್ಸ್", "timestamp": 2, "duration": 3, "position": "bottom"}
            ],
            "cta": "ಈಗಲೇ RecipeCup ನಲ್ಲಿ ಆರ್ಡರ್ ಮಾಡಿ"
        }
    else:  # english
        return {
            "caption": "Meet Lakshmi, a home chef from Bengaluru specializing in Karnataka cuisine. She uses her grandmother's 50-year-old sambar recipe.\n\nTry her signature Bisi Bele Bath today.\n\nOrder now on RecipeCup 🏠",
            "language": "english",
            "hashtags": [
                "#RecipeCup",
                "#BengaluruFood",
                "#HomemadeFood",
                "#KarnatakaFood",
                "#BangaloreFoodie",
                "#VegetarianFood",
                "#HomeChef",
                "#BengaluruEats",
                "#IndianFood",
                "#SupportLocal"
            ],
            "voiceover_script": "Lakshmi Rao is a home chef from Bengaluru. Her Bisi Bele Bath has 450 orders and a 4.8 star rating.",
            "text_overlays": [
                {"text": "4.8 ⭐", "timestamp": 0, "duration": 2, "position": "top"},
                {"text": "450+ Orders", "timestamp": 2, "duration": 3, "position": "bottom"}
            ],
            "cta": "Order now on RecipeCup"
        }


def demo_art_director(brief: Dict[str, Any], copy: Dict[str, Any]) -> Dict[str, Any]:
    """Demo art director output."""
    if brief["subject"]["type"] == "chef":
        prompt = f"Indian home chef {brief['subject']['name']} cooking in a clean modern kitchen, wearing apron, stirring a pot on stove, warm lighting, documentary style, authentic, candid moment, 4K quality, natural lighting, food photography style"
    else:
        prompt = f"Close-up shot of {brief['subject']['name']}, steam rising, garnished with fresh herbs, placed on traditional serving dish, natural lighting, shallow depth of field, food photography style, appetizing, vibrant colors, 4K quality"
    
    return {
        "media_type": "video",
        "media_prompts": [{
            "type": "video",
            "prompt": prompt,
            "duration": 5,
            "style": "cinematic"
        }],
        "text_overlays": copy["text_overlays"],
        "background_music": "calm",
        "color_grading": "warm",
        "use_existing_assets": False,
        "asset_paths": []
    }


def main():
    """Run demo pipeline."""
    print("\n" + "="*80)
    print("RECIPECUP INSTAGRAM AUTOMATION - DEMO")
    print("="*80 + "\n")
    
    print("This demo shows what the system generates WITHOUT making API calls.\n")
    
    # Test 1: Hindi (Delhi)
    print("="*80)
    print("TEST 1: HINDI REEL (DELHI)")
    print("="*80 + "\n")
    
    brief_hindi = demo_strategist("delhi", "hindi")
    print("📋 Content Strategy:")
    print(json.dumps(brief_hindi, indent=2, ensure_ascii=False))
    
    copy_hindi = demo_copywriter(brief_hindi)
    print("\n✍️  Copywriting:")
    print(f"\nCaption:\n{copy_hindi['caption']}")
    print(f"\nHashtags:\n{' '.join(copy_hindi['hashtags'])}")
    print(f"\nVoiceover Script:\n{copy_hindi['voiceover_script']}")
    
    media_hindi = demo_art_director(brief_hindi, copy_hindi)
    print(f"\n🎬 Video Prompt:\n{media_hindi['media_prompts'][0]['prompt']}")
    
    print("\n💰 Estimated Cost:")
    print("  - Agents (GPT-4o-mini): $0.0007")
    print("  - Video (Kling 3.0): $0.145")
    print("  - Voiceover (Bhashini): FREE")
    print("  - Total: $0.146")
    
    # Test 2: Kannada (Bengaluru)
    print("\n\n" + "="*80)
    print("TEST 2: KANNADA REEL (BENGALURU)")
    print("="*80 + "\n")
    
    brief_kannada = demo_strategist("bengaluru", "kannada")
    copy_kannada = demo_copywriter(brief_kannada)
    
    print(f"Caption:\n{copy_kannada['caption']}")
    print(f"\nHashtags:\n{' '.join(copy_kannada['hashtags'])}")
    print(f"\nVoiceover Script:\n{copy_kannada['voiceover_script']}")
    
    print("\n💰 Estimated Cost: $0.146")
    
    # Test 3: English (Bengaluru)
    print("\n\n" + "="*80)
    print("TEST 3: ENGLISH REEL (BENGALURU)")
    print("="*80 + "\n")
    
    brief_english = demo_strategist("bengaluru", "english")
    copy_english = demo_copywriter(brief_english)
    
    print(f"Caption:\n{copy_english['caption']}")
    print(f"\nHashtags:\n{' '.join(copy_english['hashtags'])}")
    print(f"\nVoiceover Script:\n{copy_english['voiceover_script']}")
    
    print("\n💰 Estimated Cost: $0.146")
    
    # Summary
    print("\n\n" + "="*80)
    print("SUMMARY")
    print("="*80 + "\n")
    
    print("✅ Multi-lingual support: Hindi, Kannada, English")
    print("✅ City-aware content: Delhi vs Bengaluru")
    print("✅ Authentic Indian accents (Bhashini TTS)")
    print("✅ Cost per reel: $0.146")
    print("✅ Monthly cost (12 reels): $1.75")
    print("\n📚 Next Steps:")
    print("  1. Get API keys (see QUICKSTART.md)")
    print("  2. Run: python orchestrator.py --city delhi --language hindi")
    print("  3. Check output/reels/ for generated video")
    
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    main()
