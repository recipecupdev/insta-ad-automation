# Quick Start Guide

Get your first RecipeCup reel generated in 15 minutes.

---

## Prerequisites

1. **Python 3.11+**
2. **FFmpeg** (for video assembly)
3. **API Keys** (see below)

---

## Step 1: Install Dependencies

```bash
# Clone/navigate to project
cd insta-ad-automation

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install FFmpeg
# macOS:
brew install ffmpeg

# Ubuntu/Debian:
sudo apt install ffmpeg

# Windows:
# Download from https://ffmpeg.org/download.html
```

---

## Step 2: Get API Keys

### Required (Free):

**1. OpenAI API Key** (for agents)
- Sign up: https://platform.openai.com/signup
- Get key: https://platform.openai.com/api-keys
- Cost: ~$0.001/reel

**2. Bhashini API Key** (for voiceover - FREE)
- Sign up: https://bhashini.gov.in/ulca/model/explore-models
- Create account (FREE, no credit card)
- Get API key and User ID
- Cost: $0 (FREE!)

### Choose One for Video:

**Option A: Kling 3.0** (Cheapest - $0.145/reel)
- Sign up: https://crazyrouter.com (aggregator with discount)
- Or direct: https://kling.kuaishou.com
- Get API key
- Cost: $0.145/reel

**Option B: Runway** (More reliable - $0.25/reel)
- Sign up: https://runwayml.com
- Get API key
- Cost: $0.25/reel

### Optional (for publishing):

**Instagram Graph API**
- Create Facebook App: https://developers.facebook.com/apps
- Add Instagram Graph API
- Get Instagram User ID and Access Token
- Tutorial: https://developers.facebook.com/docs/instagram-api/getting-started

**AWS S3** (for hosting videos)
- Create S3 bucket
- Get access keys
- Cost: ~$1/month

---

## Step 3: Configure Environment

```bash
# Copy example env file
cp .env.example .env

# Edit .env with your API keys
nano .env
```

Add your keys:
```bash
# Required
OPENAI_API_KEY=sk-...
BHASHINI_API_KEY=...
BHASHINI_USER_ID=...

# Choose one for video
KLING_API_KEY=...
# OR
RUNWAY_API_KEY=...

# Optional (for publishing)
IG_USER_ID=...
IG_ACCESS_TOKEN=...
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
S3_BUCKET_NAME=recipecup-instagram-assets
AWS_REGION=ap-south-1
```

---

## Step 4: Test Agents

```bash
# Test multi-lingual agents (no API calls)
python test_agents.py
```

This will show you the agent structure without making actual API calls.

---

## Step 5: Generate Your First Reel

### Hindi Reel (Delhi)

```bash
python orchestrator.py \
  --city delhi \
  --language hindi \
  --content-type chef_spotlight \
  --video-provider kling \
  --voiceover-provider bhashini
```

### Kannada Reel (Bengaluru)

```bash
python orchestrator.py \
  --city bengaluru \
  --language kannada \
  --content-type dish_showcase \
  --video-provider kling \
  --voiceover-provider bhashini
```

### English Reel (Bengaluru)

```bash
python orchestrator.py \
  --city bengaluru \
  --language english \
  --content-type chef_spotlight \
  --video-provider runway \
  --voiceover-provider bhashini
```

---

## Step 6: Check Output

Generated files will be in:
```
output/
├── videos/          # Generated videos
├── audio/           # Voiceovers
├── reels/           # Final assembled reels
└── results/         # JSON metadata
```

Open the final reel:
```bash
open output/reels/final_reel_*.mp4
```

---

## Cost Breakdown (First Reel)

| Component | Provider | Cost |
|-----------|----------|------|
| Agents (3 calls) | OpenAI GPT-4o-mini | $0.0007 |
| Video (5 sec) | Kling 3.0 | $0.145 |
| Voiceover | Bhashini (FREE) | $0 |
| **Total** | | **$0.146** |

**Compare to:** Hiring a video editor ($50-100/reel)

---

## What You Get

✅ **5-second Instagram Reel**  
✅ **Multi-lingual caption** (Hindi/Kannada/English)  
✅ **10-15 hashtags** (city-specific)  
✅ **Voiceover with Indian accent**  
✅ **Text overlays synced to video**  
✅ **Total cost: $0.15**

---

## Troubleshooting

### "FFmpeg not found"
```bash
# macOS
brew install ffmpeg

# Ubuntu
sudo apt install ffmpeg
```

### "OpenAI API key not set"
```bash
# Check .env file
cat .env | grep OPENAI

# Make sure it's loaded
source .env
```

### "Bhashini API error"
- Check API key is correct
- Verify User ID is set
- Bhashini portal: https://bhashini.gov.in/ulca

### "Kling/Runway API error"
- Check API key is valid
- Verify you have credits
- Check API status page

---

## Next Steps

### 1. Customize Brand Guidelines

Edit `config/brand_guidelines.json`:
```json
{
  "brand_name": "RecipeCup",
  "tone": "warm, authentic, community-focused",
  "forbidden_words": ["cheap", "discount"],
  ...
}
```

### 2. Add More Chefs

Edit `data/chefs/delhi.json` or `data/chefs/bengaluru.json`:
```json
{
  "chefs": [
    {
      "id": "chef_del_004",
      "name": "Your Chef Name",
      "specialty": "North Indian",
      "signature_dish": "Butter Chicken",
      "rating": 4.8,
      ...
    }
  ]
}
```

### 3. Set Up Automated Posting

```bash
# Edit crontab
crontab -e

# Add schedule (Mon/Wed/Fri at 10 AM)
0 10 * * 1,3,5 cd /path/to/project && /path/to/venv/bin/python orchestrator.py --city delhi --language hindi
```

### 4. Add Instagram Publishing

See `instagram/publisher.py` for publishing to Instagram Graph API.

### 5. Add Slack Approval

See `utils/slack_notifier.py` for HITL approval workflow.

---

## Cost Projections

### 12 Reels/Month (3 per week)

**With Kling + Bhashini:**
- Content: $1.75/month
- Infrastructure: $5/month (VPS)
- Storage: $1/month (S3)
- **Total: $7.75/month**

**With Runway + Bhashini:**
- Content: $3/month
- Infrastructure: $5/month
- Storage: $1/month
- **Total: $9/month**

**Compare to:**
- Social media manager: $500-1000/month
- **Savings: 98%**

---

## Support

- **Documentation:** See [FINAL_ARCHITECTURE.md](FINAL_ARCHITECTURE.md)
- **Platform comparison:** See [FINAL_RECOMMENDATION.md](FINAL_RECOMMENDATION.md)
- **Issues:** Check logs in `logs/` directory

---

## Success Checklist

- [ ] FFmpeg installed
- [ ] Python 3.11+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] API keys configured in .env
- [ ] Test agents run successfully
- [ ] First reel generated
- [ ] Output video plays correctly
- [ ] Caption looks good (Hindi/Kannada/English)
- [ ] Cost is as expected (~$0.15/reel)

---

**Ready to automate RecipeCup's Instagram? Let's go! 🚀**
