# RecipeCup Instagram Automation

Automated Instagram content for RecipeCup (home chef food delivery).

**Languages:** English, Hindi (हिन्दी), Kannada (ಕನ್ನಡ)  
**Cities:** Bengaluru, Delhi  
**Cost:** $1.75/month for 12 reels  
**Status:** ✅ Ready to deploy

---

## What This Does

```
User Input: "Generate Hindi reel for Delhi"
    ↓
AI Agents: Pick chef, write caption, plan video
    ↓
Video Generation: Kling 3.0 creates 5-second reel ($0.145)
    ↓
Voiceover: Bhashini TTS adds Hindi audio (FREE)
    ↓
Assembly: FFmpeg combines video + audio + text overlays
    ↓
Output: Instagram-ready reel in 2 minutes
```

**Total cost per reel: $0.146**

---

## Tech Stack

- **Video:** Kling 3.0 API ($0.145/reel) or Runway Gen-3 Turbo ($0.25/reel)
- **Voiceover:** Bhashini TTS (FREE - Indian government)
- **Agents:** OpenAI GPT-4o-mini (multi-lingual)
- **Assembly:** FFmpeg (free)
- **Publishing:** Instagram Graph API

## Quick Start

```bash
# 1. Install dependencies
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Set up API keys
cp .env.example .env
# Edit .env with:
# - OPENAI_API_KEY (agents)
# - KLING_API_KEY or RUNWAY_API_KEY (video)
# - BHASHINI_API_KEY (voiceover - FREE from bhashini.gov.in)
# - IG_ACCESS_TOKEN (Instagram)
# - SLACK_WEBHOOK_URL (approvals)

# 3. Test agents
python test_agents.py

# 4. Generate first reel
python orchestrator.py --city delhi --language hindi
```

## Project Structure

```
├── config/              # Brand guidelines, city/language config
├── data/                # Chef data (bengaluru.json, delhi.json)
├── agents/              # Strategist, Copywriter, Art Director
├── media_generation/    # Video, voiceover, assembly
├── instagram/           # Publisher, analytics
├── orchestration/       # Celery tasks
└── utils/               # Slack, DB, S3
```

## Example Output

**Hindi (Delhi):**
```
सुनीता से मिलें, दिल्ली की एक होम शेफ जो पंजाबी खाने में माहिर हैं।
वो अपने छोले को 4 घंटे धीमी आंच पर पकाती हैं।

आज ही उनका स्पेशल छोले भटूरे ऑर्डर करें।

#RecipeCup #DelhiFood #GharKaKhana #PunjabiFood
```

**Kannada (Bengaluru):**
```
ಲಕ್ಷ್ಮಿ ಅವರನ್ನು ಭೇಟಿಯಾಗಿ, ಬೆಂಗಳೂರಿನ ಹೋಮ್ ಚೆಫ್.
ಅವರು ತಮ್ಮ ಅಜ್ಜಿಯ 50 ವರ್ಷಗಳ ಹಳೆಯ ಸಾಂಬಾರ್ ರೆಸಿಪಿ ಬಳಸುತ್ತಾರೆ।

#RecipeCup #BengaluruFood #ಮನೆಯಅಡುಗೆ
```

## Cost (12 reels/month)

**Cheapest (Kling + Bhashini):** $1.74/month  
**Recommended (Runway + Bhashini):** $3/month  
**Compare to:** Social media manager ($500-1000/month)

See [FINAL_RECOMMENDATION.md](FINAL_RECOMMENDATION.md) for detailed comparison.

## Documentation

- **[FINAL_ARCHITECTURE.md](FINAL_ARCHITECTURE.md)** - Complete system design
- **[FINAL_RECOMMENDATION.md](FINAL_RECOMMENDATION.md)** - Platform comparison & cost analysis

## Deployment

```bash
# Schedule automated posts (Mon/Wed/Fri)
crontab -e

0 10 * * 1,3,5 python orchestrator.py --city bengaluru --language english
0 15 * * 1,3,5 python orchestrator.py --city delhi --language hindi
```

Deploy to $5/month VPS (DigitalOcean/Hetzner) or run locally.
