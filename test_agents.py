"""
Test script for multi-lingual agents.
Run this to test the agent pipeline without API keys.
"""

import json
from agents.strategist import ContentStrategistAgent
from agents.copywriter import CopywriterAgent
from agents.art_director import ArtDirectorAgent


def load_json(filepath: str) -> dict:
    """Load JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def test_strategist():
    """Test content strategist agent."""
    print("\n" + "="*80)
    print("TESTING CONTENT STRATEGIST AGENT")
    print("="*80 + "\n")
    
    chefs_blr = load_json("data/chefs/bengaluru.json")
    chefs_del = load_json("data/chefs/delhi.json")
    
    strategist = ContentStrategistAgent()
    
    print("Test 1: Bengaluru (English)")
    print("-" * 40)
    try:
        brief_blr = strategist.execute(
            city="bengaluru",
            language="english",
            content_type_preference="chef_spotlight",
            available_chefs=chefs_blr["chefs"]
        )
        print(json.dumps(brief_blr, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
        print("(This is expected if OPENAI_API_KEY is not set)")
    
    print("\n" + "-" * 40)
    print("Test 2: Delhi (Hindi)")
    print("-" * 40)
    try:
        brief_del = strategist.execute(
            city="delhi",
            language="hindi",
            content_type_preference="dish_showcase",
            available_chefs=chefs_del["chefs"]
        )
        print(json.dumps(brief_del, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
        print("(This is expected if OPENAI_API_KEY is not set)")


def test_copywriter():
    """Test copywriter agent."""
    print("\n" + "="*80)
    print("TESTING COPYWRITER AGENT (MULTI-LINGUAL)")
    print("="*80 + "\n")
    
    brand_guidelines = load_json("config/brand_guidelines.json")
    city_config = load_json("config/city_config.json")
    language_config = load_json("config/language_config.json")
    
    copywriter = CopywriterAgent()
    
    sample_brief_hindi = {
        "content_type": "chef_spotlight",
        "city": "delhi",
        "language": "hindi",
        "subject": {
            "type": "chef",
            "id": "chef_del_001",
            "name": "Sunita Verma",
            "key_details": ["10 years cooking", "Punjabi specialist", "4.9 rating"]
        },
        "format": "reel",
        "angle": "Third-generation cook from Old Delhi",
        "target_emotion": "inspiration",
        "hook": "Meet the chef who learned from her grandmother in Old Delhi",
        "duration": 10,
        "media_strategy": "ai_video"
    }
    
    sample_brief_kannada = {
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
        "angle": "Traditional Karnataka comfort food",
        "target_emotion": "hunger",
        "hook": "This Bisi Bele Bath has 450+ orders",
        "duration": 5,
        "media_strategy": "ai_video"
    }
    
    print("Test 1: Hindi Caption (Delhi)")
    print("-" * 40)
    try:
        copy_hindi = copywriter.execute(
            content_brief=sample_brief_hindi,
            brand_guidelines=brand_guidelines,
            city_config=city_config["delhi"],
            language_config=language_config
        )
        print("CAPTION (Hindi):")
        print(copy_hindi["caption"])
        print("\nVOICEOVER SCRIPT:")
        print(copy_hindi["voiceover_script"])
        print("\nHASHTAGS:")
        print(" ".join(copy_hindi["hashtags"]))
        print("\nCTA:")
        print(copy_hindi["cta"])
    except Exception as e:
        print(f"Error: {e}")
        print("(This is expected if OPENAI_API_KEY is not set)")
    
    print("\n" + "-" * 40)
    print("Test 2: Kannada Caption (Bengaluru)")
    print("-" * 40)
    try:
        copy_kannada = copywriter.execute(
            content_brief=sample_brief_kannada,
            brand_guidelines=brand_guidelines,
            city_config=city_config["bengaluru"],
            language_config=language_config
        )
        print("CAPTION (Kannada):")
        print(copy_kannada["caption"])
        print("\nVOICEOVER SCRIPT:")
        print(copy_kannada["voiceover_script"])
        print("\nHASHTAGS:")
        print(" ".join(copy_kannada["hashtags"]))
        print("\nCTA:")
        print(copy_kannada["cta"])
    except Exception as e:
        print(f"Error: {e}")
        print("(This is expected if OPENAI_API_KEY is not set)")


def test_art_director():
    """Test art director agent."""
    print("\n" + "="*80)
    print("TESTING ART DIRECTOR AGENT")
    print("="*80 + "\n")
    
    art_director = ArtDirectorAgent()
    
    sample_brief = {
        "content_type": "dish_showcase",
        "city": "bengaluru",
        "language": "english",
        "subject": {
            "type": "dish",
            "name": "Paneer Tikka",
            "chef_name": "Rajesh Kumar"
        },
        "format": "reel",
        "duration": 5,
        "media_strategy": "ai_video"
    }
    
    sample_copy = {
        "caption": "4.9 stars. 200+ orders. One paneer tikka 🔥",
        "voiceover_script": "Chef Rajesh marinates his paneer for 12 hours using homemade spices. No shortcuts, just authentic flavors.",
        "text_overlays": [
            {"text": "4.9 ⭐", "timestamp": 0, "duration": 2, "position": "top"},
            {"text": "200+ Orders", "timestamp": 2, "duration": 3, "position": "bottom"}
        ]
    }
    
    print("Test: AI Video Generation")
    print("-" * 40)
    try:
        media_plan = art_director.execute(
            content_brief=sample_brief,
            copy=sample_copy
        )
        print(json.dumps(media_plan, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
        print("(This is expected if OPENAI_API_KEY is not set)")


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("RECIPECUP MULTI-LINGUAL AGENT TESTING")
    print("="*80)
    print("\nThis script tests the agent pipeline for Hindi, Kannada, and English.")
    print("Set OPENAI_API_KEY environment variable to run actual tests.")
    print("\n" + "="*80)
    
    test_strategist()
    test_copywriter()
    test_art_director()
    
    print("\n" + "="*80)
    print("TESTING COMPLETE")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
