# RecipeCup Instagram Automation - Final Architecture

**Context:** Food delivery platform (home chefs + cloud kitchens) targeting vegetarian audience in Bengaluru and Delhi.

**Requirements:**
- AI-generated video content (primary)
- Support for authentic chef-provided images (secondary)
- Multi-lingual support (English, Hindi, Kannada)
- Production-grade but cost-optimized
- Scalable as they expand to more cities

---

## QUICK REFERENCE - RECOMMENDED STACK

**Video Generation:**
- **MVP:** Kling 3.0 API ($0.145/reel, 4K quality)
- **Production:** Runway Gen-3 Turbo ($0.25/reel, more reliable)

**Voiceover:**
- **Bhashini TTS** (FREE, Indian government, authentic accents)

**Agents:**
- **OpenAI GPT-4o-mini** (multi-lingual: Hindi, Kannada, English)

**Orchestration:**
- **Celery + Redis** (MVP) → Temporal (scale)

**Cost:**
- **MVP:** $1.75/month (12 reels with Kling + Bhashini)
- **Production:** $3/month (12 reels with Runway + Bhashini)

See [FINAL_RECOMMENDATION.md](FINAL_RECOMMENDATION.md) for detailed platform comparison.

---

## 1. SYSTEM ARCHITECTURE OVERVIEW

### Hybrid Approach: Production-Ready + Cost-Conscious

```
┌─────────────────────────────────────────────────────────────────┐
│                    Content Input Layer                           │
│                                                                  │
│  Manual Prompts          Chef Database         Asset Library    │
│  - Campaign ideas        - Names, stories      - Chef photos    │
│  - Festival posts        - Specialties         - Dish images    │
│  - Offers/announcements  - Ratings            - Videos (if any) │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│              Orchestration Layer (Temporal Lite)                 │
│                                                                  │
│  Use: Celery + Redis (MVP) → Temporal (when scaling)           │
│  Why: Celery is simpler for 10-50 posts/week                   │
│       Temporal when hitting 100+ posts/week or multi-city       │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Agent Pipeline (LLM Layer)                    │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Agent 1: Content Strategist (Multi-lingual)              │  │
│  │ Input: Prompt + City + Language preference               │  │
│  │ Output: Content brief (format, emotion, target audience) │  │
│  │ Model: GPT-4o-mini ($0.15/1M tokens)                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              ↓                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Agent 2: Copywriter (City-aware, Multi-lingual)          │  │
│  │ Input: Content brief + Brand guidelines + Language       │  │
│  │ Output: Caption (Hindi/Kannada/English), Hashtags,       │  │
│  │         Voiceover script, Text overlays                  │  │
│  │ Model: GPT-4o-mini                                       │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              ↓                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Agent 3: Art Director (Food-specific)                    │  │
│  │ Input: Content brief + Voiceover script                  │  │
│  │ Output: Media generation prompts (image/video)           │  │
│  │ Decision: Use chef photo OR generate AI content          │  │
│  │ Model: GPT-4o-mini                                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                  Media Generation Layer                          │
│                                                                  │
│  Decision Tree:                                                  │
│  ├─ Has chef photo? → Use real image + text overlays           │
│  ├─ Need video? → Generate with AI (Runway/Luma)               │
│  └─ Need images? → Generate with AI (Flux/Midjourney)          │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Image Generation (Flux via Replicate)                    │  │
│  │ Cost: $0.03/image                                        │  │
│  │ Latency: 10-20 seconds                                   │  │
│  │ Use for: Dish close-ups, ambiance shots                 │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Video Generation (Choose One)                            │  │
│  │                                                          │  │
│  │ Option 1: Kling 3.0 (CHEAPEST - RECOMMENDED FOR MVP)    │  │
│  │ Cost: $0.029/second ($0.145 for 5-sec reel)            │  │
│  │ Quality: 4K/60fps, Very Good                           │  │
│  │                                                          │  │
│  │ Option 2: Runway Gen-3 Turbo (RELIABLE)                │  │
│  │ Cost: $0.05/second ($0.25 for 5-sec reel)              │  │
│  │ Quality: 1080p, Very Good, Better support              │  │
│  │                                                          │  │
│  │ Option 3: Seedance 2.0 (BUDGET)                        │  │
│  │ Cost: $0.06/second ($0.30 for 5-sec reel)              │  │
│  │ Quality: 720p-2K, Good                                  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Voiceover (Bhashini TTS - RECOMMENDED)                   │  │
│  │ Cost: FREE (Indian Government)                           │  │
│  │ Latency: 2-5 seconds                                     │  │
│  │ Languages: Hindi, Kannada, English (Indian accents)     │  │
│  │ Quality: Good, authentic Indian voices                   │  │
│  │                                                          │  │
│  │ Alternative: Google Cloud TTS                            │  │
│  │ Cost: $0.016/1k chars ($0.008/reel)                     │  │
│  │ Quality: Better, but less authentic for Indian audience │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Assembly (FFmpeg + Remotion Hybrid)                      │  │
│  │ - FFmpeg for simple overlays (free)                     │  │
│  │ - Remotion for branded templates (when needed)          │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                   Content Safety Layer                           │
│  - AWS Rekognition (check for inappropriate content)            │
│  - Text moderation (check caption for offensive language)       │
│  Cost: $0.001/image, $0.10/min of video                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                  Human-in-the-Loop (HITL)                        │
│                                                                  │
│  Slack Webhook (Primary)                                        │
│  ├─ Preview video/image                                         │
│  ├─ Show caption in target language                            │
│  ├─ Buttons: Approve / Regenerate / Edit / Cancel              │
│  └─ Waits for response (timeout: 24 hours)                     │
│                                                                  │
│  Web Dashboard (Secondary - Phase 2)                            │
│  └─ Streamlit for MVP, Next.js for production                  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    Publishing Layer                              │
│                                                                  │
│  Instagram Graph API                                             │
│  ├─ Create media container                                      │
│  ├─ Poll for processing status                                  │
│  ├─ Publish to feed                                             │
│  └─ Cross-post to Facebook (free reach)                        │
│                                                                  │
│  Future: WhatsApp Business API (for chef notifications)         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                  Analytics & Learning Layer                      │
│  - Fetch Instagram Insights (likes, saves, shares, reach)      │
│  - Track performance by language, city, content type            │
│  - Feed top performers back to agents (auto-learning)           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. TECH STACK DECISION MATRIX

### Orchestration: Celery → Temporal Migration Path

| Phase | Tool | Why | When to Migrate |
|-------|------|-----|-----------------|
| **MVP (Month 1-3)** | Celery + Redis | Simple, cheap ($5/mo VPS), fast to build | When hitting 50+ posts/week or need workflow versioning |
| **Scale (Month 4+)** | Temporal | Durable execution, handles long video generation, better error recovery | When expanding to 5+ cities or running 24/7 automation |

**Decision:** Start with Celery. Migrate to Temporal when you feel the pain (workflow crashes during video generation, need to pause/resume jobs).

### LLM Provider: OpenAI vs Anthropic vs Local

| Provider | Model | Cost (per 1M tokens) | Latency | Multi-lingual Quality |
|----------|-------|---------------------|---------|----------------------|
| OpenAI | GPT-4o-mini | $0.15 (input) | Fast | Excellent (Hindi, Kannada) |
| OpenAI | GPT-4o | $2.50 (input) | Fast | Excellent |
| Anthropic | Claude 3.5 Haiku | $0.80 (input) | Fast | Good (but weaker in Indic languages) |
| Local | Llama 3.1 8B | Free (GPU cost) | Slow | Poor (Indic languages) |

**Decision:** GPT-4o-mini for all agents. It's 10x cheaper than GPT-4o and handles Hindi/Kannada well. Only use GPT-4o if quality is noticeably bad.

### Video Generation: Kling vs Runway vs Seedance ⭐ UPDATED

| Provider | Model | Cost/sec | Cost (5-sec) | Quality | Latency | Food Realism |
|----------|-------|----------|--------------|---------|---------|--------------|
| **Kling 3.0** | **via Crazyrouter** | **$0.029** | **$0.145** | **4K/60fps** | **1-2 min** | **Excellent** |
| Runway | Gen-3 Turbo | $0.05 | $0.25 | 1080p | 1-2 min | Very Good |
| Seedance 2.0 | via aggregators | $0.06 | $0.30 | 720p-2K | 30 sec | Good |
| Runway | Gen-3 Alpha | $0.50 | $2.50 | 1080p | 2-3 min | Excellent |
| Luma | Dream Machine | $0.12 | $0.60 | 1080p | 2-4 min | Good |

**Decision:** 
- **MVP:** Kling 3.0 ($0.145/reel) - Cheapest, 4K quality
- **Production:** Runway Gen-3 Turbo ($0.25/reel) - More reliable, better support
- **Hybrid:** Mix both (70% Kling, 30% Runway for important posts)

**Cost Example (12 reels/month):**
- Kling 3.0: $1.74/month
- Runway Turbo: $3/month
- Runway Alpha: $30/month

**40% cost savings with Kling vs Runway Turbo.**

### Image Generation: Flux vs Midjourney vs DALL-E

| Provider | Model | Cost | Quality | Food Realism | API Stability |
|----------|-------|------|---------|--------------|---------------|
| Replicate | Flux.1 Pro | $0.03/image | Excellent | Very good | Stable |
| Replicate | Flux.1 Schnell | $0.003/image | Good | Good | Stable |
| Midjourney | v6 | $0.06/image | Excellent | Best | Unstable (unofficial API) |
| OpenAI | DALL-E 3 | $0.04/image | Good | Okay | Stable |

**Decision:** Flux.1 Schnell for MVP ($0.003/image = 10x cheaper). Use Flux.1 Pro for hero images (chef spotlights).

### Voiceover: Bhashini vs Google TTS vs ElevenLabs ⭐ UPDATED

| Provider | Cost | Quality | Indian Accents | Languages | Data Privacy |
|----------|------|---------|----------------|-----------|--------------|
| **Bhashini (Govt)** | **FREE** | **Good** | **Yes (authentic)** | **22 Indian languages** | **India-based** |
| Google Cloud TTS | $0.016/1k chars | Very Good | Yes (Wavenet) | English, Hindi, Kannada | US-based |
| Azure TTS | $0.016/1k chars | Good | Yes | English, Hindi, Kannada | US-based |
| ElevenLabs | $0.30/1k chars | Excellent | Custom voices | English, Hindi | US-based |

**Decision:** 
- **MVP & Production:** Bhashini TTS (FREE, authentic Indian voices)
- **Premium content:** Google TTS or ElevenLabs (if Bhashini quality insufficient)

**Cost Example (100-word script = 500 chars):**
- Bhashini: FREE
- Google TTS: $0.008
- ElevenLabs: $0.15

**For 12 reels/month:**
- Bhashini: $0
- Google TTS: $0.10
- ElevenLabs: $1.80

**100% cost savings + more authentic Indian accents with Bhashini.**

### Assembly: FFmpeg vs Remotion

| Tool | Cost | Complexity | Use Case |
|------|------|------------|----------|
| FFmpeg | Free | Medium | Simple text overlays, audio sync |
| Remotion | Free (compute cost) | High | Branded templates, complex animations |

**Decision:** FFmpeg for MVP. Add Remotion in Phase 2 if you need fancy branded templates.

---

## 3. MULTI-LINGUAL STRATEGY

### Language Distribution (Based on City)

| City | Primary Language | Secondary | Instagram Audience Preference |
|------|-----------------|-----------|-------------------------------|
| Bengaluru | English | Kannada | 60% English, 30% Kannada, 10% Hindi |
| Delhi | Hindi | English | 70% Hindi, 30% English |

### Implementation Approach

**Option 1: Generate in English, Translate (Cheaper)**
```python
# Generate caption in English
caption_en = copywriter_agent(brief, language="english")

# Translate to target language
caption_hi = translate(caption_en, target="hindi")
caption_kn = translate(caption_en, target="kannada")
```

**Cost:** $0.15/1M tokens (GPT-4o-mini) + $0 (translation is cheap)

**Option 2: Generate Natively in Target Language (Better Quality)**
```python
# Generate directly in Hindi
caption_hi = copywriter_agent(brief, language="hindi")
```

**Cost:** Same ($0.15/1M tokens)

**Decision:** Option 2 (native generation). GPT-4o-mini handles Hindi/Kannada well, and native generation sounds more natural.

### Voiceover Strategy

For reels, voiceover language MUST match caption language:
- Delhi post (Hindi caption) → Hindi voiceover
- Bengaluru post (Kannada caption) → Kannada voiceover

**Implementation:**
```python
# In copywriter agent
if city == "delhi":
    language = "hindi"
    voice_id = "google-hi-IN-Wavenet-D"  # Male Hindi voice
elif city == "bengaluru":
    language = "kannada"
    voice_id = "google-kn-IN-Wavenet-A"  # Female Kannada voice

voiceover = generate_voiceover(script, language=language, voice_id=voice_id)
```

### Hashtag Strategy (Multi-lingual)

Mix English + Local language hashtags:

**Delhi:**
```
#RecipeCup #DelhiFood #HomemadeFood #GharKaKhana #DelhiFoodie #VegetarianFood #HomeChef #DelhiEats
```

**Bengaluru:**
```
#RecipeCup #BengaluruFood #HomemadeFood #NammaOoru #BangaloreFoodie #VegetarianFood #HomeChef #BengaluruEats
```

---

## 4. COST OPTIMIZATION STRATEGIES

### Per-Post Cost Breakdown (5-second Reel) ⭐ UPDATED

**Option 1: Ultra-Cheap (Kling + Bhashini)**

| Component | Provider | Cost |
|-----------|----------|------|
| Content Strategist | GPT-4o-mini (1k tokens) | $0.0002 |
| Copywriter | GPT-4o-mini (2k tokens) | $0.0003 |
| Art Director | GPT-4o-mini (1k tokens) | $0.0002 |
| Video Generation | Kling 3.0 (5 sec) | $0.145 |
| Voiceover | Bhashini TTS (FREE) | $0 |
| Content Safety | AWS Rekognition (optional) | $0.10 |
| Instagram API | Free | $0 |
| **Total per Reel** | | **$0.146** (or $0.246 with safety) |

**Option 2: Reliable (Runway + Bhashini)**

| Component | Provider | Cost |
|-----------|----------|------|
| Content Strategist | GPT-4o-mini (1k tokens) | $0.0002 |
| Copywriter | GPT-4o-mini (2k tokens) | $0.0003 |
| Art Director | GPT-4o-mini (1k tokens) | $0.0002 |
| Video Generation | Runway Gen-3 Turbo (5 sec) | $0.25 |
| Voiceover | Bhashini TTS (FREE) | $0 |
| Content Safety | AWS Rekognition (optional) | $0.10 |
| Instagram API | Free | $0 |
| **Total per Reel** | | **$0.251** (or $0.351 with safety) |

### Monthly Cost (12 Reels) ⭐ UPDATED

| Approach | Content Cost | Infra (VPS) | Storage (S3) | Total |
|----------|-------------|-------------|--------------|-------|
| **Kling + Bhashini** | $1.75 | $5 | $1 | **$7.75** |
| **Runway + Bhashini** | $3.01 | $5 | $1 | **$9.01** |
| **Original (Runway + Google)** | $4.32 | $5 | $1 | **$10.32** |

**Savings: $2.57/month (25% cheaper) with Kling + Bhashini**

### Cost Reduction Tactics ⭐ UPDATED

1. **Use Kling 3.0 Instead of Runway**
   - Kling: $0.145/reel vs Runway: $0.25/reel
   - Savings: $0.105/reel = $1.26/month (12 reels)

2. **Use Bhashini TTS Instead of Google TTS**
   - Bhashini: FREE vs Google: $0.008/reel
   - Savings: $0.10/month (12 reels)

3. **Use Chef Photos When Available**
   - Real photo + text overlay = $0.05 (vs $0.146 for AI reel)
   - Savings: $0.10/post

4. **Skip Content Safety for Chef-Provided Photos**
   - Only run Rekognition on AI-generated content
   - Savings: $0.10/post

5. **Batch Video Generation**
   - Generate 3 videos at once (some providers offer bulk discounts)
   - Savings: ~5-10%

**Optimized Cost: $2-5/month** (with Kling + Bhashini + 50% chef photos)

---

## 5. PROJECT STRUCTURE (PRODUCTION-READY)

```
insta-ad-automation/
├── config/
│   ├── brand_guidelines.json       # RecipeCup brand voice
│   ├── city_config.json            # City-specific settings (language, hashtags)
│   ├── content_calendar.json       # Posting schedule
│   └── secrets.env                 # API keys (gitignored)
│
├── data/
│   ├── chefs/
│   │   ├── bengaluru.json          # Bengaluru chefs
│   │   └── delhi.json              # Delhi chefs
│   ├── dishes/
│   │   ├── bengaluru.json
│   │   └── delhi.json
│   ├── reviews.json
│   └── assets/                     # Chef-provided photos/videos
│       ├── chefs/
│       ├── dishes/
│       └── videos/
│
├── agents/
│   ├── base_agent.py               # Base class with retry logic
│   ├── strategist.py               # Content strategist (city-aware)
│   ├── copywriter.py               # Multi-lingual copywriter
│   └── art_director.py             # Media planning agent
│
├── media_generation/
│   ├── image_gen.py                # Flux via Replicate
│   ├── video_gen.py                # Runway Gen-3 Turbo
│   ├── voiceover_gen.py            # Google Cloud TTS (multi-lingual)
│   ├── assembler.py                # FFmpeg assembly
│   └── content_safety.py           # AWS Rekognition moderation
│
├── instagram/
│   ├── publisher.py                # Instagram Graph API client
│   ├── analytics.py                # Fetch Insights API
│   └── cross_poster.py             # Post to Facebook, Twitter
│
├── orchestration/
│   ├── celery_app.py               # Celery configuration
│   ├── tasks.py                    # Celery tasks (agent calls, media gen)
│   └── workflows.py                # Task chains (strategist -> copywriter -> ...)
│
├── utils/
│   ├── slack_notifier.py           # HITL approval via Slack
│   ├── db.py                       # PostgreSQL client (job state)
│   ├── s3_client.py                # AWS S3 for media storage
│   ├── logger.py                   # Structured logging
│   └── cost_tracker.py             # Track API costs per job
│
├── tests/
│   ├── test_agents.py
│   ├── test_media_generation.py
│   └── test_instagram_api.py
│
├── output/                         # Generated content (before approval)
│
├── logs/                           # Application logs
│
├── orchestrator.py                 # Main entry point (CLI)
├── requirements.txt
├── Dockerfile                      # For deployment
├── docker-compose.yml              # Local dev environment
├── README.md
└── .env.example
```

---

## 6. IMPLEMENTATION ROADMAP (8 Weeks)

### Phase 1: Foundation (Weeks 1-2)

**Week 1: Setup + Agent Development**
- [ ] Project structure setup
- [ ] PostgreSQL schema (jobs, posts, analytics)
- [ ] Celery + Redis setup
- [ ] Brand guidelines JSON (RecipeCup voice, city-specific rules)
- [ ] Content Strategist agent (city-aware, multi-lingual)
- [ ] Copywriter agent (Hindi, Kannada, English)
- [ ] Art Director agent
- [ ] Unit tests for agents

**Week 2: Media Generation Pipeline** ⭐ UPDATED
- [ ] Kling 3.0 API integration (via Crazyrouter or direct)
- [ ] Runway API integration (Gen-3 Turbo) - as fallback/alternative
- [ ] Bhashini TTS integration (Hindi, Kannada, English voices) - FREE
- [ ] FFmpeg assembly script (video + audio + text overlays)
- [ ] AWS Rekognition integration (content safety) - optional
- [ ] S3 client (upload/download media)
- [ ] Test end-to-end: prompt → video → S3
- [ ] Compare Kling vs Runway quality

**Deliverable:** Working pipeline that generates multi-lingual reels with cost comparison

---

### Phase 2: Instagram + HITL (Weeks 3-4)

**Week 3: Instagram Integration**
- [ ] Instagram Graph API client
  - [ ] Create media container (Reels, Images)
  - [ ] Poll processing status
  - [ ] Publish to feed
  - [ ] Error handling (rate limits, video processing failures)
- [ ] Idempotency logic (store `ig_container_id` in DB)
- [ ] Cross-posting to Facebook
- [ ] Test with RecipeCup Instagram account

**Week 4: Human-in-the-Loop**
- [ ] Slack webhook integration
- [ ] Approval request sender (video preview + caption)
- [ ] Flask endpoint to receive Slack button clicks
- [ ] Celery task pause/resume logic
- [ ] Timeout handling (auto-reject after 24 hours)
- [ ] Test approval flow end-to-end

**Deliverable:** Automated posting with human approval gate

---

### Phase 3: Multi-City + Scheduling (Weeks 5-6)

**Week 5: City-Specific Logic**
- [ ] City config JSON (language, hashtags, posting times)
- [ ] Content strategist: city-aware content selection
- [ ] Copywriter: language switching (Hindi for Delhi, Kannada for Bengaluru)
- [ ] Voiceover: language-specific voices
- [ ] Hashtag generator: city-specific tags
- [ ] Test posts for both cities

**Week 6: Content Calendar + Automation**
- [ ] Content calendar JSON (Mon/Wed/Fri schedule)
- [ ] Cron job setup (auto-trigger pipeline)
- [ ] Content variety logic (don't repeat same chef twice)
- [ ] Festival detection (Diwali, Holi, Navratri)
- [ ] Auto-generate themed content for festivals
- [ ] Test full automation (no manual intervention)

**Deliverable:** Fully automated, multi-city, multi-lingual posting

---

### Phase 4: Analytics + Optimization (Weeks 7-8)

**Week 7: Analytics Dashboard**
- [ ] Fetch Instagram Insights API (likes, comments, saves, reach)
- [ ] Store analytics in PostgreSQL
- [ ] Streamlit dashboard:
  - [ ] Post performance by city
  - [ ] Post performance by language
  - [ ] Post performance by content type
  - [ ] Cost per post
  - [ ] Engagement rate trends
- [ ] Export reports (CSV, PDF)

**Week 8: Auto-Learning + Cost Optimization**
- [ ] Identify top-performing posts (high save rate)
- [ ] Extract patterns (caption style, video length, hooks)
- [ ] Feed insights back to Copywriter agent (RAG)
- [ ] A/B testing: generate 2 caption variants, track performance
- [ ] Cost tracking dashboard (API usage per job)
- [ ] Alert if job exceeds cost threshold ($1/post)

**Deliverable:** Self-improving system with analytics

---

## 7. AGENT PROMPTS (MULTI-LINGUAL, CITY-AWARE)

### Content Strategist Prompt

```python
STRATEGIST_PROMPT = """You are a content strategist for RecipeCup, a food delivery platform in India.

CONTEXT:
- RecipeCup connects home chefs and cloud kitchens with customers
- Focus: Homemade vegetarian food
- Cities: Bengaluru (tech crowd, English/Kannada), Delhi (diverse, Hindi/English)
- Competitors: Zomato, Swiggy (but we emphasize homemade quality + support local chefs)

INPUT:
- City: {city}
- Target language: {language}
- Content calendar slot: {day_of_week}
- Available chefs: {chef_list}
- Available dishes: {dish_list}
- Recent posts: {last_5_posts} (avoid repetition)
- Upcoming festivals: {festivals} (e.g., Diwali, Navratri)

CONTENT TYPES:
1. Chef Spotlight - Introduce a home chef (story, specialty, signature dish)
2. Dish Showcase - Highlight a popular dish (close-up, ratings, chef name)
3. Customer Story - Testimonial or review
4. Behind-the-Scenes - Chef cooking process, kitchen tour
5. Festival Special - Themed content for festivals

OUTPUT (strict JSON):
{{
  "content_type": "chef_spotlight" | "dish_showcase" | "customer_story" | "bts" | "festival_special",
  "city": "bengaluru" | "delhi",
  "language": "english" | "hindi" | "kannada",
  "subject": {{
    "type": "chef" | "dish",
    "id": "chef_123",
    "name": "Priya Sharma",
    "key_details": ["5 years cooking", "Gujarati specialist", "4.8 rating"]
  }},
  "format": "reel" | "image" | "carousel",
  "angle": "Heartwarming story of homemaker turned entrepreneur",
  "target_emotion": "inspiration" | "hunger" | "trust" | "curiosity",
  "hook": "Meet the home chef who quit her corporate job to cook full-time",
  "duration": 5 | 10 | 15 (seconds, for reels),
  "media_strategy": "ai_video" | "chef_photo" | "ai_image"
}}

RULES:
- Don't feature the same chef twice in a row
- Prioritize chefs with ratings 4.5+
- Alternate between emotional (chef stories) and transactional (dish showcases)
- For festivals, create themed content (e.g., Navratri -> fasting-friendly dishes)
- For Delhi, prefer Hindi (70% of audience)
- For Bengaluru, prefer English (60% of audience), use Kannada for special occasions
- If chef has provided photos/videos, use "chef_photo" strategy (cheaper)
- Default to "ai_video" for reels if no chef assets available
"""
```

### Copywriter Prompt (Multi-lingual)

```python
COPYWRITER_PROMPT = """You are a copywriter for RecipeCup's Instagram account.

BRAND VOICE:
- Warm, authentic, community-focused
- Celebrate home chefs (not just the food)
- Emphasize: homemade quality, health, supporting local, vegetarian
- Conversational but not overly casual
- Use local language naturally (Hindi/Kannada/English based on city)

BRAND GUIDELINES:
- Never say: "cheap", "discount", "limited time offer"
- Always emphasize: "homemade", "authentic", "fresh", "local chef", "vegetarian"
- Tone: Inspiring, trustworthy, community-driven
- Emoji usage: Minimal (1-2 max, food-related only)

INPUT:
{{content_brief}}
Language: {language}
City: {city}

OUTPUT (strict JSON):
{{
  "caption": "150-200 char Instagram caption with line breaks",
  "language": "hindi" | "kannada" | "english",
  "hashtags": ["#RecipeCup", "#DelhiFood", ...] (10-15 hashtags, mix English + local),
  "voiceover_script": "30-50 word script for reel voiceover (in target language)",
  "text_overlays": [
    {{"text": "Meet Priya", "timestamp": 0, "duration": 2, "position": "top"}},
    {{"text": "Home Chef | Gujarati Specialist", "timestamp": 2, "duration": 3, "position": "bottom"}}
  ],
  "cta": "Order now on RecipeCup" | "Link in bio" | "Tag a foodie friend"
}}

CAPTION STRUCTURE:
Line 1: Hook (stop the scroll) - in target language
Line 2-3: Story/details
Line 4: Call-to-action

EXAMPLE (Chef Spotlight - Hindi for Delhi):
"इस होम शेफ की दाल ढोकली के 500+ ऑर्डर्स 🏠

प्रिया ने अपनी कॉर्पोरेट जॉब छोड़कर दिल्ली में अपनी दादी की रेसिपी शेयर करना शुरू किया। अब वो द्वारका से फुल-टाइम खाना बनाती हैं।

आज ही ऑर्डर करें RecipeCup पर।

#RecipeCup #DelhiFood #GharKaKhana #GujaratiFood #HomeChef #Vegetarian"

EXAMPLE (Dish Showcase - Kannada for Bengaluru):
"4.9 ಸ್ಟಾರ್ಸ್. 200+ ಆರ್ಡರ್ಸ್. ಒಂದು ಪನೀರ್ ಟಿಕ್ಕಾ 🔥

ಚೆಫ್ ರಾಜೇಶ್ ಅವರ ಸೀಕ್ರೆಟ್? 12 ಗಂಟೆ ಮ್ಯಾರಿನೇಟ್ ಮಾಡುವುದು ಮತ್ತು ಹೋಮ್ಮೇಡ್ ಮಸಾಲೆ ಬಳಸುವುದು.

ಈಗಲೇ ಆರ್ಡರ್ ಮಾಡಿ RecipeCup ನಲ್ಲಿ.

#RecipeCup #BengaluruFood #HomemadeFood #PaneerTikka #Vegetarian"

EXAMPLE (English for Bengaluru):
"This home chef's biryani has a 2-week waitlist 🍚

Fatima's secret? She slow-cooks her veg biryani for 3 hours using her grandmother's Hyderabadi recipe. No shortcuts, just authentic flavors.

Order now on RecipeCup.

#RecipeCup #BengaluruFood #Biryani #HomemadeFood #Vegetarian"

RULES:
- Keep captions under 200 characters (Instagram truncates)
- First line MUST hook (question, surprising fact, emotional statement)
- Always include chef's name (builds personal connection)
- End with clear CTA
- Hashtags: Mix branded (#RecipeCup), category (#HomemadeFood), local (#DelhiFood / #BengaluruFood)
- For Hindi: Use Devanagari script, natural conversational Hindi (not formal)
- For Kannada: Use Kannada script, simple everyday language
- Voiceover script should match caption language and be concise (30-50 words max)
"""
```

### Art Director Prompt

```python
ART_DIRECTOR_PROMPT = """You are an art director for RecipeCup's Instagram content.

CONTEXT:
- RecipeCup is a food delivery platform (home chefs + cloud kitchens)
- Content must look authentic, not overly polished
- Target audience: vegetarian food lovers in Bengaluru and Delhi

INPUT:
{{content_brief}}
{{voiceover_script}}
Media strategy: {media_strategy} (ai_video | chef_photo | ai_image)

OUTPUT (strict JSON):
{{
  "media_type": "video" | "image" | "carousel",
  "media_prompts": [
    {{
      "type": "video" | "image",
      "prompt": "Detailed prompt for AI generation",
      "duration": 5 (seconds, for video),
      "style": "cinematic" | "documentary" | "food_photography"
    }}
  ],
  "text_overlays": [
    {{
      "text": "Meet Priya",
      "font": "Helvetica Bold",
      "color": "#FFFFFF",
      "position": "top_center",
      "timestamp": 0,
      "duration": 2
    }}
  ],
  "background_music": "upbeat" | "calm" | "traditional" | "none",
  "color_grading": "warm" | "vibrant" | "natural"
}}

PROMPT ENGINEERING GUIDELINES (for AI video/image generation):

For FOOD CLOSE-UPS:
"Close-up shot of {dish_name}, steam rising, garnished with {garnish}, placed on a {surface}, natural lighting, shallow depth of field, food photography style, appetizing, vibrant colors"

For CHEF COOKING:
"Indian home chef {chef_name} cooking in a clean modern kitchen, wearing apron, stirring a pot on stove, warm lighting, documentary style, authentic, candid moment"

For DISH SHOWCASE (Reel):
"Cinematic shot of {dish_name} being served, slow motion, steam rising, garnished with fresh herbs, placed on wooden table, natural window lighting, food videography, 4K quality"

RULES:
- If media_strategy is "chef_photo", output: {{"media_type": "image", "use_existing": true, "asset_path": "data/assets/chefs/chef_123.jpg"}}
- If media_strategy is "ai_video", generate detailed video prompts (focus on food, not people's faces to avoid uncanny valley)
- If media_strategy is "ai_image", generate food photography prompts
- For vegetarian food, emphasize freshness, colors, garnishes
- Avoid generic prompts like "delicious food" - be specific (dish name, ingredients, plating)
- Text overlays should be minimal (2-3 max), readable (high contrast)
- Background music should match content emotion (upbeat for exciting dishes, calm for chef stories)
"""
```

---

## 8. DEPLOYMENT STRATEGY

### Option 1: VPS (Recommended for MVP)

**Provider:** DigitalOcean, Hetzner, or AWS Lightsail

**Specs:**
- 2 vCPU, 4GB RAM, 80GB SSD
- Cost: $12-20/month

**Setup:**
```bash
# Install dependencies
sudo apt update
sudo apt install python3.11 redis-server postgresql ffmpeg

# Clone repo
git clone https://github.com/recipecup/insta-ad-automation.git
cd insta-ad-automation

# Setup Python environment
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Setup database
sudo -u postgres psql
CREATE DATABASE recipecup_automation;
CREATE USER recipecup WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE recipecup_automation TO recipecup;

# Run migrations
python manage.py migrate

# Start Celery worker
celery -A orchestration.celery_app worker --loglevel=info &

# Start Celery beat (scheduler)
celery -A orchestration.celery_app beat --loglevel=info &

# Start Flask app (for Slack webhooks)
python utils/slack_notifier.py &
```

**Cron Job (Auto-posting):**
```bash
# Edit crontab
crontab -e

# Add schedule (Mon/Wed/Fri at 10 AM IST)
0 10 * * 1,3,5 cd /home/recipecup/insta-ad-automation && /home/recipecup/insta-ad-automation/venv/bin/python orchestrator.py --city bengaluru --language english
0 15 * * 1,3,5 cd /home/recipecup/insta-ad-automation && /home/recipecup/insta-ad-automation/venv/bin/python orchestrator.py --city delhi --language hindi
```

### Option 2: Docker + AWS ECS (For Scale)

**When to use:** When expanding to 5+ cities or running 50+ posts/week.

```yaml
# docker-compose.yml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: recipecup_automation
      POSTGRES_USER: recipecup
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine

  celery_worker:
    build: .
    command: celery -A orchestration.celery_app worker --loglevel=info
    depends_on:
      - postgres
      - redis
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - RUNWAY_API_KEY=${RUNWAY_API_KEY}

  celery_beat:
    build: .
    command: celery -A orchestration.celery_app beat --loglevel=info
    depends_on:
      - postgres
      - redis

  flask_app:
    build: .
    command: python utils/slack_notifier.py
    ports:
      - "5000:5000"
    depends_on:
      - postgres
      - redis

volumes:
  postgres_data:
```

---

## 9. MONITORING & OBSERVABILITY

### Key Metrics to Track

**System Health:**
- Pipeline success rate (target: >95%)
- Average pipeline duration (target: <5 minutes)
- API failure rate (Runway, Instagram, etc.)
- Cost per post (target: <$0.50)

**Content Performance:**
- Engagement rate by city (likes + comments + saves / reach)
- Save rate (saves / reach) - best indicator of content quality
- Follower growth rate
- Best performing content type (chef spotlight vs dish showcase)
- Best performing language (Hindi vs Kannada vs English)

### Logging Strategy

```python
# utils/logger.py
import structlog

logger = structlog.get_logger()

# Log every agent call
logger.info("agent_call", agent="strategist", city="delhi", duration_ms=1234, tokens_used=1500, cost=0.0002)

# Log every media generation
logger.info("media_generation", type="video", provider="runway", duration_sec=5, cost=0.25, latency_ms=120000)

# Log every Instagram post
logger.info("instagram_publish", city="delhi", language="hindi", post_id="abc123", media_type="reel")

# Log errors
logger.error("pipeline_failed", stage="video_generation", error="Runway API timeout", job_id="xyz789")
```

### Alerting (via Slack)

```python
# Alert on failures
if pipeline_failed:
    send_slack_alert(f"🚨 Pipeline failed at {stage}: {error}")

# Alert on high costs
if job_cost > 1.0:
    send_slack_alert(f"💰 Job {job_id} cost ${job_cost} (threshold: $1)")

# Alert on low engagement
if engagement_rate < 0.02:  # <2%
    send_slack_alert(f"📉 Post {post_id} has low engagement ({engagement_rate}%)")
```

---

## 10. MIGRATION PATH: CELERY → TEMPORAL

When to migrate:
- Hitting 100+ posts/week
- Need workflow versioning (change logic mid-execution)
- Complex error recovery (retry specific steps, not entire pipeline)
- Expanding to 5+ cities

**Migration Steps:**

1. **Install Temporal** (use Temporal Cloud to avoid ops burden)
2. **Rewrite Celery tasks as Temporal activities**
3. **Rewrite task chains as Temporal workflows**
4. **Run both systems in parallel for 1 week**
5. **Switch traffic to Temporal**
6. **Deprecate Celery**

**Example: Celery Task → Temporal Activity**

```python
# Before (Celery)
@celery_app.task
def generate_copy(brief):
    return copywriter_agent(brief)

# After (Temporal)
@activity.defn
async def generate_copy(brief: dict) -> dict:
    return copywriter_agent(brief)
```

**Example: Celery Chain → Temporal Workflow**

```python
# Before (Celery)
chain(
    strategist_task.s(prompt),
    copywriter_task.s(),
    video_gen_task.s(),
    publish_task.s()
).apply_async()

# After (Temporal)
@workflow.defn
class ContentPipeline:
    @workflow.run
    async def run(self, prompt: str) -> str:
        brief = await workflow.execute_activity(
            strategist_activity, prompt, start_to_close_timeout=timedelta(seconds=30)
        )
        copy = await workflow.execute_activity(
            copywriter_activity, brief, start_to_close_timeout=timedelta(seconds=30)
        )
        video = await workflow.execute_activity(
            video_gen_activity, copy, start_to_close_timeout=timedelta(minutes=5)
        )
        post_id = await workflow.execute_activity(
            publish_activity, video, start_to_close_timeout=timedelta(minutes=2)
        )
        return post_id
```

---

## 11. SUCCESS CRITERIA

### Month 1 (MVP Launch)
- [ ] 12 posts published (3/week × 4 weeks)
- [ ] 2 cities supported (Bengaluru, Delhi)
- [ ] 2 languages supported (English, Hindi)
- [ ] <$15/month total cost
- [ ] 100% posts approved by human before publishing

### Month 3 (Optimization)
- [ ] 36 posts published
- [ ] 3 languages supported (+ Kannada)
- [ ] Engagement rate >2% (industry average for food accounts)
- [ ] Follower growth >5%/month
- [ ] <$10/month cost (due to optimizations)

### Month 6 (Scale)
- [ ] 72 posts published
- [ ] 80% posts auto-approved (only 20% need human review)
- [ ] Engagement rate >3%
- [ ] Follower growth >10%/month
- [ ] Auto-learning from top performers (RAG feedback loop)

---

## 12. NEXT STEPS

1. **Get access from your friend:**
   - RecipeCup app database (chefs, dishes, reviews)
   - Instagram Business Account
   - Facebook Business Manager (to create app)
   - Slack workspace for approvals

2. **Set up development environment:**
   - AWS account (S3, Rekognition)
   - OpenAI API key
   - Replicate API key
   - Runway API key
   - Google Cloud account (TTS)

3. **Start Week 1 implementation:**
   - Project structure
   - Agent development
   - Test with sample data

Ready to start building? I can scaffold the entire project structure, implement the agents, and have you generating your first multi-lingual RecipeCup reel in the next 2-3 hours.
