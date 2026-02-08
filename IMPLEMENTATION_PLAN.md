# Implementation Plan - Robust Marketing Automation

## Current State vs Target State

### Current (Simple System)
- **3 agents:** strategist, copywriter, art-director
- **Linear execution:** Agent 1 → Agent 2 → Agent 3 → Media Gen → Publish
- **No orchestration:** Simple function calls
- **No state management:** In-memory only
- **No gates:** No human approval
- **No analytics:** Basic logging only

### Target (Robust System)
- **62 agents** across 10 stages
- **Event-driven:** Redis Streams orchestration
- **State machine:** Pure transition functions
- **PostgreSQL:** Persistent state
- **Human gates:** 3 approval points
- **Full analytics:** Performance tracking, ROI, attribution

---

## Phase 1: Foundation (Week 1)

### 1.1 Database Setup
```sql
-- Create tables (see COMPLETE_MARKETING_AGENTS.md for full schema)
CREATE TABLE content_runs (...);
CREATE TABLE agents (...);
CREATE TABLE gates (...);
CREATE TABLE content_assets (...);
CREATE TABLE published_posts (...);
CREATE TABLE post_performance (...);
```

**Files to create:**
- `db/schema.sql`
- `db/migrations/`
- `utils/db_client.py`

### 1.2 Event System
```python
# utils/event_bus.py
import redis

class EventBus:
    def __init__(self):
        self.redis = redis.Redis(host='localhost', port=6379)
    
    def publish(self, stream: str, event: dict):
        self.redis.xadd(stream, event)
    
    def consume(self, stream: str, consumer_group: str):
        # XREADGROUP implementation
        pass
```

**Files to create:**
- `utils/event_bus.py`
- `utils/redis_client.py`

### 1.3 Base Agent Update
Update `agents/base_agent.py` to include:
- Heartbeat mechanism
- Event publishing
- Cost tracking
- State persistence

**Changes:**
```python
class BaseAgent:
    def __init__(self, content_id: str, role: str):
        self.content_id = content_id
        self.role = role
        self.event_bus = EventBus()
        self.db = DatabaseClient()
        
    async def execute(self, input_data: dict):
        # Start heartbeat
        heartbeat = self.start_heartbeat()
        
        # Record agent start
        await self.db.record_agent_start(self.content_id, self.role)
        
        try:
            # Execute LLM call
            result = await self._call_llm(...)
            
            # Publish completion event
            await self.event_bus.publish('ig-auto:events', {
                'type': 'agent_completed',
                'contentId': self.content_id,
                'agentRole': self.role,
                'output': result,
                'cost': self.cost
            })
            
            return result
        finally:
            heartbeat.cancel()
```

---

## Phase 2: Market Intelligence Stage (Week 2)

### 2.1 Create Intelligence Agents
Implement 8 new agents:
- `agents/intelligence/trend_scout.py`
- `agents/intelligence/competitor_analyzer.py`
- `agents/intelligence/audience_insights_miner.py`
- `agents/intelligence/seasonal_calendar_planner.py`
- `agents/intelligence/local_event_tracker.py`
- `agents/intelligence/search_intent_analyzer.py`
- `agents/intelligence/viral_predictor.py`
- `agents/intelligence/intelligence_synthesizer.py`

**Example:**
```python
# agents/intelligence/trend_scout.py
from agents.base_agent import BaseAgent

class TrendScoutAgent(BaseAgent):
    def get_system_prompt(self):
        return """You are a Trend Scout for RecipeCup...
        
        Monitor and identify:
        1. Food trends on Instagram
        2. Viral recipes and dishes
        3. Seasonal patterns
        
        Output JSON:
        {
          "foodTrends": [...],
          "socialTrends": [...],
          "seasonalOpportunities": [...]
        }
        """
    
    async def execute(self, input_data: dict):
        # Get Instagram trends via API
        instagram_trends = await self.fetch_instagram_trends()
        
        # Get Google Trends
        google_trends = await self.fetch_google_trends()
        
        # Analyze with LLM
        result = await self._call_llm(
            system_prompt=self.get_system_prompt(),
            user_prompt=f"Analyze trends: {instagram_trends}, {google_trends}"
        )
        
        return result
```

### 2.2 Intelligence Orchestrator
```python
# orchestrators/intelligence_orchestrator.py
class IntelligenceOrchestrator:
    async def run_daily_intelligence(self):
        # Run 7 agents in parallel
        results = await asyncio.gather(
            self.trend_scout.execute(),
            self.competitor_analyzer.execute(),
            self.audience_insights.execute(),
            # ...
        )
        
        # Synthesize
        intelligence_report = await self.synthesizer.execute(results)
        
        # Publish event
        await self.event_bus.publish('ig-auto:events', {
            'type': 'intelligence_completed',
            'report': intelligence_report
        })
```

---

## Phase 3: Campaign Strategy Stage (Week 3)

### 3.1 Create Strategy Agents
- `agents/strategy/goal_setter.py`
- `agents/strategy/budget_allocator.py`
- `agents/strategy/targeting_strategist.py`
- `agents/strategy/channel_planner.py`
- `agents/strategy/competitive_positioning.py`
- `agents/strategy/risk_assessor.py`
- `agents/strategy/strategy_synthesizer.py`

### 3.2 Human Gate Implementation
```python
# gates/strategy_approval_gate.py
class StrategyApprovalGate:
    async def create_gate(self, content_id: str, strategy: dict):
        # Create gate in database
        gate_id = await self.db.create_gate(
            content_id=content_id,
            gate_name='strategy_approval',
            status='pending'
        )
        
        # Send Slack notification
        await self.slack.send_approval_request(
            gate_id=gate_id,
            strategy=strategy,
            buttons=['Approve', 'Reject', 'Request Changes']
        )
        
        # Publish gate event
        await self.event_bus.publish('ig-auto:events', {
            'type': 'gate_created',
            'contentId': content_id,
            'gateId': gate_id,
            'gateName': 'strategy_approval'
        })
```

---

## Phase 4: Content Planning Stage (Week 4)

### 4.1 Create Planning Agents
- `agents/planning/content_calendar_builder.py`
- `agents/planning/hook_generator.py`
- `agents/planning/chef_selector_advanced.py`
- `agents/planning/story_arc_designer.py`
- `agents/planning/ugc_curator.py`
- `agents/planning/collaboration_planner.py`
- `agents/planning/content_mix_optimizer.py`
- `agents/planning/cta_designer.py`
- `agents/planning/content_planning_synthesizer.py`

### 4.2 Update Existing Agents
Enhance current strategist to work within the new framework:
```python
# agents/planning/chef_selector_advanced.py (evolution of strategist)
class ChefSelectorAdvancedAgent(BaseAgent):
    async def execute(self, input_data: dict):
        # Get intelligence report
        intelligence = input_data['intelligence_report']
        
        # Get available chefs
        chefs = await self.db.get_available_chefs(city=input_data['city'])
        
        # Check recent features (avoid repetition)
        recent_features = await self.db.get_recent_chef_features(days=14)
        
        # Select chef strategically
        result = await self._call_llm(
            system_prompt=self.get_system_prompt(),
            user_prompt=f"""
            Intelligence: {intelligence}
            Available chefs: {chefs}
            Recently featured: {recent_features}
            
            Select best chef to feature and explain why.
            """
        )
        
        return result
```

---

## Phase 5: State Machine Implementation (Week 5)

### 5.1 State Machine Core
```python
# orchestrators/state_machine.py
from enum import Enum
from typing import Tuple, List

class PipelineState(Enum):
    INTELLIGENCE_RUNNING = "intelligence_running"
    AWAITING_STRATEGY_GATE = "awaiting_strategy_gate"
    STRATEGY_RUNNING = "strategy_running"
    PLANNING_RUNNING = "planning_running"
    CREATIVE_PRODUCTION_RUNNING = "creative_production_running"
    QUALITY_ASSURANCE_RUNNING = "quality_assurance_running"
    AWAITING_CONTENT_APPROVAL = "awaiting_content_approval"
    # ... more states

class Event:
    type: str
    content_id: str
    payload: dict

class Effect:
    type: str  # 'dispatch_agent', 'create_gate', 'publish_event'
    params: dict

def transition(
    state: PipelineState,
    event: Event
) -> Tuple[PipelineState, List[Effect]]:
    """Pure function for state transitions."""
    
    if state == PipelineState.INTELLIGENCE_RUNNING:
        if event.type == 'agent_completed' and event.payload['agentRole'] == 'intelligence-synthesizer':
            return (
                PipelineState.STRATEGY_RUNNING,
                [
                    Effect(type='dispatch_agent', params={'role': 'goal-setter', ...}),
                    Effect(type='dispatch_agent', params={'role': 'budget-allocator', ...}),
                    # ... dispatch all strategy agents in parallel
                ]
            )
    
    elif state == PipelineState.STRATEGY_RUNNING:
        if event.type == 'agent_completed' and event.payload['agentRole'] == 'strategy-synthesizer':
            return (
                PipelineState.AWAITING_STRATEGY_GATE,
                [Effect(type='create_gate', params={'gateName': 'strategy_approval'})]
            )
    
    elif state == PipelineState.AWAITING_STRATEGY_GATE:
        if event.type == 'gate_decision' and event.payload['decision'] == 'approved':
            return (
                PipelineState.PLANNING_RUNNING,
                [Effect(type='dispatch_agent', params={'role': 'content-calendar-builder', ...})]
            )
    
    # ... more transitions
    
    return (state, [])  # No transition
```

### 5.2 Orchestrator Consumer
```python
# orchestrators/main_orchestrator.py
class MainOrchestrator:
    def __init__(self):
        self.event_bus = EventBus()
        self.db = DatabaseClient()
        
    async def run(self):
        """Main event loop."""
        while True:
            # Read events from Redis
            events = await self.event_bus.consume(
                stream='ig-auto:events',
                consumer_group='orchestrator'
            )
            
            for event in events:
                await self.handle_event(event)
    
    async def handle_event(self, event: Event):
        # Get current state from DB
        content_run = await self.db.get_content_run(event.content_id)
        current_state = PipelineState(content_run['status'])
        
        # Run state transition
        next_state, effects = transition(current_state, event)
        
        # Update state in DB
        await self.db.update_content_run_state(event.content_id, next_state)
        
        # Execute effects
        for effect in effects:
            await self.execute_effect(effect, event.content_id)
    
    async def execute_effect(self, effect: Effect, content_id: str):
        if effect.type == 'dispatch_agent':
            await self.dispatch_agent(content_id, effect.params['role'])
        elif effect.type == 'create_gate':
            await self.create_gate(content_id, effect.params['gateName'])
        elif effect.type == 'publish_event':
            await self.event_bus.publish('ig-auto:events', effect.params)
```

---

## Phase 6: Remaining Stages (Weeks 6-8)

### Week 6: Creative Production + Quality
- Implement creative production agents (8 agents)
- Implement quality & compliance agents (6 agents)
- Update existing copywriter agents to work in new framework

### Week 7: Targeting + Publishing + Engagement
- Implement targeting agents (5 agents)
- Implement publishing agents (4 agents)
- Implement engagement agents (6 agents)

### Week 8: Optimization + Analytics
- Implement optimization agents (5 agents)
- Implement analytics agents (4 agents)
- Build dashboards

---

## Phase 7: Migration Strategy

### Option A: Big Bang (Not Recommended)
- Switch all at once
- High risk

### Option B: Gradual Migration (Recommended)
1. **Stage 1:** Deploy new system in parallel
   - Run both old and new systems
   - Compare outputs
   
2. **Stage 2:** Shadow mode
   - New system processes everything
   - But old system still publishes
   - Monitor new system for errors

3. **Stage 3:** Gradual cutover
   - Week 1: 10% of posts via new system
   - Week 2: 50%
   - Week 3: 100%

4. **Stage 4:** Retire old system

---

## File Structure (Updated)

```
insta-ad-automation/
├── agents/
│   ├── base_agent.py (UPDATED)
│   ├── intelligence/
│   │   ├── trend_scout.py (NEW)
│   │   ├── competitor_analyzer.py (NEW)
│   │   ├── audience_insights_miner.py (NEW)
│   │   └── ... (8 agents total)
│   ├── strategy/
│   │   ├── goal_setter.py (NEW)
│   │   ├── budget_allocator.py (NEW)
│   │   └── ... (7 agents total)
│   ├── planning/
│   │   ├── content_calendar_builder.py (NEW)
│   │   ├── hook_generator.py (NEW)
│   │   ├── chef_selector_advanced.py (NEW - evolution of strategist)
│   │   └── ... (9 agents total)
│   ├── creative/
│   │   ├── copywriter_hindi.py (UPDATED)
│   │   ├── copywriter_kannada.py (UPDATED)
│   │   └── ... (8 agents total)
│   ├── quality/
│   │   └── ... (6 agents)
│   ├── targeting/
│   │   └── ... (5 agents)
│   ├── publishing/
│   │   └── ... (4 agents)
│   ├── engagement/
│   │   ├── comment_responder.py (NEW)
│   │   ├── dm_automation.py (NEW)
│   │   └── ... (6 agents total)
│   ├── optimization/
│   │   └── ... (5 agents)
│   └── analytics/
│       └── ... (4 agents)
├── orchestrators/
│   ├── state_machine.py (NEW)
│   ├── main_orchestrator.py (NEW)
│   ├── intelligence_orchestrator.py (NEW)
│   └── ... (orchestrator per stage)
├── gates/
│   ├── base_gate.py (NEW)
│   ├── strategy_approval_gate.py (NEW)
│   ├── content_approval_gate.py (NEW)
│   └── publish_approval_gate.py (NEW)
├── utils/
│   ├── event_bus.py (NEW)
│   ├── redis_client.py (NEW)
│   ├── db_client.py (NEW)
│   ├── slack_client.py (NEW)
│   └── s3_client.py (EXISTING)
├── db/
│   ├── schema.sql (NEW)
│   └── migrations/ (NEW)
├── config/
│   ├── brand_guidelines.json (EXISTING)
│   ├── city_config.json (EXISTING)
│   ├── language_config.json (EXISTING)
│   └── agent_config.json (NEW)
├── media_generation/ (EXISTING - no changes)
├── instagram/ (EXISTING - no changes)
├── orchestrator.py (KEEP for backward compatibility)
└── orchestrator_v2.py (NEW - event-driven version)
```

---

## Testing Strategy

### Unit Tests
- Test each agent independently
- Mock LLM responses
- Test state transitions

### Integration Tests
- Test stage orchestrators
- Test event flow
- Test gate approvals

### End-to-End Tests
- Run full pipeline
- Verify all stages execute
- Check final output quality

### Performance Tests
- Measure agent latency
- Track cost per post
- Monitor Redis throughput

---

## Deployment

### Infrastructure
- **Database:** PostgreSQL on DigitalOcean ($15/month)
- **Redis:** Redis on DigitalOcean ($15/month)
- **App Server:** Droplet ($10/month)
- **Total:** $40/month

### Monitoring
- **Sentry:** Error tracking
- **Datadog:** APM and metrics (optional)
- **Grafana:** Custom dashboards

---

## Success Metrics

### Technical
- Pipeline success rate >95%
- Average latency <5 minutes per post
- Agent success rate >98%
- Cost per post <$2.50

### Business
- Engagement rate +50%
- Content consistency score >90%
- Human review time reduced by 80%
- Marketing team time saved: 20 hours/week

---

## Next Steps

1. **Week 1:** Set up database and event system
2. **Week 2:** Implement market intelligence stage
3. **Week 3:** Implement strategy stage with gates
4. **Week 4:** Implement content planning stage
5. **Week 5:** Build state machine and orchestrator
6. **Weeks 6-8:** Implement remaining stages
7. **Week 9:** Testing and bug fixes
8. **Week 10:** Shadow deployment
9. **Week 11:** Gradual cutover
10. **Week 12:** Full migration complete

**Timeline:** 12 weeks to full implementation
