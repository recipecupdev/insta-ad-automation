# RecipeCup Instagram Automation - Implementation Plan

---

## Content Strategy

### Target Audience
- Vegetarian food lovers in Delhi/NCR
- Health-conscious millennials (25-40 years)
- People tired of restaurant food, want homemade quality
- Support local/home chefs mindset

### Content Pillars (3 posts/week = 12 posts/month)

1. **Chef Spotlights** (5 posts/month)
   - Introduce home chefs on the platform
   - Their story, specialty, signature dish
   - Format: Carousel (3 slides: chef photo, dish, call-to-action)

2. **Dish Showcases** (4 posts/month)
   - Highlight popular/trending dishes
   - Include ratings, chef name, price
   - Format: Single image post or Reel (if video available)

3. **Customer Stories** (2 posts/month)
   - Testimonials, reviews
   - Before/after (switching from Zomato to RecipeCup)
   - Format: Carousel with text overlays

4. **Behind-the-Scenes** (1 post/month)
   - How platform works
   - Chef preparation process
   - Format: Reel (if video) or Carousel

---

## Tech Stack (Cost-Optimized)

### Core Components
- **Language:** Python 3.11+
- **LLM:** OpenAI GPT-4o-mini (cheapest, $0.15/1M tokens)
- **Image Processing:** Pillow (free, for adding text overlays to existing photos)
- **Video Assembly:** FFmpeg (free, only if chef provides video)
- **Storage:** Local filesystem initially, then AWS S3 (pay-as-you-go)
- **Orchestration:** Simple Python script (no Celery/Temporal needed)
- **Approval:** Slack webhook (free)

### Monthly Cost Estimate
- OpenAI API: ~$5/month (12 posts × 3 agents × ~10k tokens)
- AWS S3: ~$1/month (image storage)
- VPS (optional): $5/month (DigitalOcean droplet)
- **Total: $10-15/month**

Compare to hiring a social media manager: $500-1000/month

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Content Sources                          │
│  - RecipeCup database (chefs, dishes, reviews)              │
│  - Chef-submitted photos (via app)                          │
│  - Manual campaign prompts (festivals, offers)              │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                  Python Orchestrator                         │
│  orchestrator.py (runs 3x/week via cron)                    │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    Agent Pipeline                            │
│                                                              │
│  1. Content Strategist                                       │
│     Input: Content calendar, available assets                │
│     Output: Content brief (type, chef/dish to feature)       │
│                                                              │
│  2. Copywriter                                               │
│     Input: Content brief + brand guidelines                  │
│     Output: Caption, hashtags, text overlays                 │
│                                                              │
│  3. Media Assembler                                          │
│     Input: Existing photos + text overlays                   │
│     Output: Final Instagram-ready image/carousel             │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                  Slack Approval Gate                         │
│  - Preview image + caption                                   │
│  - Approve/Reject buttons                                    │
│  - Waits for human decision                                  │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│              Instagram Graph API Publisher                   │
│  - Upload media to Instagram                                 │
│  - Cross-post to Facebook (free reach boost)                │
│  - Log post ID for analytics                                 │
└─────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
insta-ad-automation/
├── config/
│   ├── brand_guidelines.json      # RecipeCup brand voice, tone
│   ├── content_calendar.json      # What to post when
│   └── secrets.env                # API keys (gitignored)
│
├── data/
│   ├── chefs.json                 # Chef database (synced from app)
│   ├── dishes.json                # Popular dishes with ratings
│   ├── reviews.json               # Customer testimonials
│   └── assets/                    # Chef/dish photos
│       ├── chefs/
│       └── dishes/
│
├── agents/
│   ├── strategist.py              # Picks content type + subject
│   ├── copywriter.py              # Writes captions + hashtags
│   └── media_assembler.py         # Adds text overlays to images
│
├── instagram/
│   ├── publisher.py               # Instagram Graph API client
│   └── analytics.py               # Fetch post performance (future)
│
├── utils/
│   ├── slack_notifier.py          # Send approval requests
│   ├── image_processor.py         # Pillow helpers for text overlays
│   └── db_sync.py                 # Sync data from RecipeCup app DB
│
├── output/                        # Generated posts (before approval)
│
├── orchestrator.py                # Main pipeline runner
├── requirements.txt
├── README.md
└── .env.example
```

---

## Implementation Timeline

### Week 1: Foundation (Days 1-7)

**Day 1-2: Project Setup**
- Create project structure
- Set up Python virtual environment
- Install dependencies (openai, pillow, requests, python-dotenv)
- Create brand guidelines JSON (RecipeCup's tone, colors, hashtags)

**Day 3-4: Data Pipeline**
- Create sample data files (chefs.json, dishes.json)
- Write script to sync data from RecipeCup app database
- Organize existing chef/dish photos into assets folder

**Day 5-7: Agent Implementation**
- Build Content Strategist agent
- Build Copywriter agent
- Test agents with sample data (output to console)

**Deliverable:** Agents that can generate Instagram captions from chef/dish data

---

### Week 2: Media Processing + Instagram (Days 8-14)

**Day 8-10: Media Assembler**
- Build image processor (add text overlays to photos using Pillow)
- Create templates for different content types (chef spotlight, dish showcase)
- Test with sample images

**Day 11-12: Instagram Integration**
- Set up Instagram Business Account + Facebook App
- Get long-lived access token
- Build publisher.py (create post, handle errors)
- Test with dummy post to Instagram test account

**Day 13-14: End-to-End Test**
- Run full pipeline: data -> agents -> media -> Instagram
- Debug any issues
- Verify post appears correctly on Instagram

**Deliverable:** Working pipeline that can publish to Instagram

---

### Week 3: Approval Flow + Automation (Days 15-21)

**Day 15-17: Slack Integration**
- Set up Slack webhook
- Build approval request sender (image preview + buttons)
- Build Flask endpoint to receive Slack button clicks
- Test approval/reject flow

**Day 18-19: Content Calendar**
- Create content_calendar.json (what to post on Mon/Wed/Fri)
- Build scheduler logic (picks next content based on calendar)
- Add variety (don't repeat same chef twice in a row)

**Day 20-21: Polish + Deploy**
- Add error handling (API failures, missing images)
- Add logging (track what was posted, when, performance)
- Deploy to cheap VPS or run locally with cron

**Deliverable:** Fully automated system running 3x/week

---

### Week 4: Optimization (Days 22-28)

**Day 22-23: A/B Testing**
- Generate 2 caption variants for same image
- Track which performs better (save/share rate)
- Feed learnings back to Copywriter agent

**Day 24-25: Analytics Dashboard**
- Fetch Instagram Insights API (likes, comments, reach, saves)
- Simple Streamlit dashboard showing post performance
- Identify top-performing content types

**Day 26-28: Content Expansion**
- Add Reel support (if chefs provide video)
- Add Story support (daily chef highlights)
- Add carousel support (multi-image posts)

**Deliverable:** Optimized system with performance tracking

---

## Agent Prompts (RecipeCup-Specific)

### Content Strategist Prompt

```
You are a content strategist for RecipeCup, a food delivery platform connecting home chefs with customers in Delhi, India.

CONTEXT:
- RecipeCup focuses on homemade vegetarian food from local home chefs
- Target audience: health-conscious millennials who value authenticity
- Competitors: Zomato, Swiggy (but we emphasize homemade quality)
- USP: Support local home chefs, authentic regional cuisine, healthier than restaurant food

AVAILABLE CONTENT TYPES:
1. Chef Spotlight - Introduce a home chef (their story, specialty)
2. Dish Showcase - Highlight a popular dish (ratings, chef, price)
3. Customer Story - Testimonial or review
4. Behind-the-Scenes - How platform works, chef preparation

INPUT:
- Content calendar slot: {day_of_week}, {content_type_preference}
- Available chefs: {chef_list}
- Available dishes: {dish_list}
- Recent posts: {last_5_posts} (to avoid repetition)

OUTPUT (strict JSON):
{
  "content_type": "chef_spotlight" | "dish_showcase" | "customer_story" | "bts",
  "subject": {
    "type": "chef" | "dish",
    "id": "chef_123" | "dish_456",
    "name": "Priya Sharma" | "Paneer Tikka",
    "key_details": ["5 years cooking", "Gujarati specialist"] | ["4.9 stars", "200+ orders"]
  },
  "angle": "Heartwarming story of homemaker turned entrepreneur",
  "target_emotion": "inspiration" | "hunger" | "trust" | "curiosity",
  "hook": "Meet the home chef who quit her corporate job to cook full-time"
}

RULES:
- Don't feature the same chef twice in a row
- Prioritize chefs with high ratings (4.5+)
- Alternate between emotional (chef stories) and transactional (dish showcases)
- Consider festivals/seasons (e.g., Navratri -> Gujarati fasting food)
```

### Copywriter Prompt

```
You are a copywriter for RecipeCup's Instagram account.

BRAND VOICE:
- Warm, authentic, community-focused
- Celebrate home chefs (not just the food)
- Emphasize homemade quality, health, supporting local
- Conversational but not overly casual
- Use Hindi/English mix naturally (e.g., "ghar ka khana" instead of "home food")

BRAND GUIDELINES:
- Never say: "cheap", "discount", "limited time offer"
- Always emphasize: "homemade", "authentic", "fresh", "local chef"
- Tone: Inspiring, trustworthy, community-driven
- Emoji usage: Minimal (1-2 max, food-related only)

INPUT:
{content_brief}

OUTPUT (strict JSON):
{
  "caption": "150-200 char Instagram caption with line breaks",
  "hashtags": ["#RecipeCup", "#HomemadeFood", "#DelhiFood", ...] (10-15 hashtags),
  "text_overlays": [
    {"text": "Meet Priya", "position": "top", "style": "bold"},
    {"text": "Home Chef | Gujarati Specialist", "position": "bottom", "style": "regular"}
  ],
  "cta": "Order now on RecipeCup app" | "Link in bio" | "Tag a foodie friend"
}

CAPTION STRUCTURE:
Line 1: Hook (stop the scroll)
Line 2-3: Story/details
Line 4: Call-to-action

EXAMPLE (Chef Spotlight):
"This home chef's dal dhokli has 500+ orders 🏠

Priya left her corporate job to share her grandmother's recipes with Delhi. Now she cooks full-time from her home kitchen in Dwarka.

Try her authentic Gujarati thali today.

#RecipeCup #HomemadeFood #DelhiFood #GujaratiFood #HomeChef #SupportLocal"

EXAMPLE (Dish Showcase):
"4.9 stars. 200+ orders. One paneer tikka 🔥

Chef Rajesh's secret? Marinating for 12 hours and using homemade spices. No shortcuts, just authentic flavors.

Order now on RecipeCup.

#RecipeCup #PaneerTikka #DelhiFood #HomemadeFood #Vegetarian"

RULES:
- Keep captions under 200 characters (Instagram truncates after 125 on feed)
- First line MUST hook (question, surprising fact, emotional statement)
- Always include chef's name (builds personal connection)
- End with clear CTA
- Hashtags: Mix of branded (#RecipeCup), category (#HomemadeFood), and local (#DelhiFood)
```

---

## Cost Breakdown (Monthly)

### Scenario: 12 posts/month (3 posts/week)

**AI Costs:**
- Content Strategist: 12 calls × 1k tokens × $0.15/1M = $0.002
- Copywriter: 12 calls × 2k tokens × $0.15/1M = $0.004
- Total OpenAI: ~$0.01/month (negligible)

**Infrastructure:**
- AWS S3: 100 images × $0.023/GB = ~$1/month
- VPS (optional): $5/month (DigitalOcean)
- Domain (optional): $12/year = $1/month

**Total: $6-7/month**

**Time Saved:**
- Manual posting: 2 hours/post × 12 posts = 24 hours/month
- Automated: 2 hours/month (review + approve)
- **Savings: 22 hours/month**

**ROI:**
If your friend values his time at even ₹500/hour ($6/hour), that's ₹11,000/month ($132/month) saved for a ₹500/month ($6/month) investment.

---

## Phase 2 Enhancements (After 3 months)

Once the basic system is running smoothly:

1. **Auto-Learning from Analytics**
   - Track which posts get most saves/shares
   - Feed top-performing captions back to Copywriter agent
   - Adjust content mix based on performance

2. **Chef Onboarding Content**
   - Auto-generate welcome posts when new chefs join
   - Interview chefs via form, auto-create spotlight post

3. **Seasonal Campaigns**
   - Detect festivals (Diwali, Holi, Navratri)
   - Auto-generate themed content (e.g., "Top 5 Navratri fasting dishes")

4. **Cross-Platform**
   - Auto-post to Facebook, Twitter
   - Generate WhatsApp status images for chefs to share

5. **User-Generated Content**
   - Monitor Instagram for customer posts tagging @recipecup
   - Auto-request permission to repost
   - Generate "Customer Love" carousel posts

---

## Success Metrics

Track these to measure impact:

**Engagement:**
- Follower growth rate (target: 10% month-over-month)
- Average likes per post (target: 3% of followers)
- Average saves per post (target: 1% of followers)
- Comments per post (target: 10+ per post)

**Business Impact:**
- App downloads from Instagram (track via UTM links)
- Orders from Instagram traffic (track via promo codes)
- Chef signups mentioning Instagram

**Efficiency:**
- Time spent on social media (target: <2 hours/week)
- Cost per post (target: <₹50 = $0.60)
- Posts published on schedule (target: 100% consistency)

---

## Next Steps

1. Review this plan with your friend (RecipeCup founder)
2. Get access to:
   - RecipeCup app database (chef/dish data)
   - Existing chef/dish photos
   - Instagram Business Account credentials
3. Set up development environment
4. Start Week 1 implementation

Ready to build? I can scaffold the project structure and implement Week 1 agents right now.
