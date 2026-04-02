# Migration Guide - From Single Agent to Multi-Agent System

## Overview

This guide explains how to migrate from the existing single-agent CurateAI system to the new production-grade multi-agent architecture.

**Key Changes:**
- ✅ **Single Agent** → **6 Specialized Agents** (Router + 5 specialists)
- ✅ **Monolithic Prompt** → **8 Sectioned Prompts** 
- ✅ **Global LLM Config** → **Per-Agent Model Selection**
- ✅ **Manual Routing** → **Intelligent Router Agent**
- ✅ **Limited Debugging** → **Complete Routing Traces**

---

## Phase 1: Installation & Setup

### Step 1: Create New Module Structure

```bash
# From project root
mkdir -p core agents config
touch core/__init__.py agents/__init__.py
```

### Step 2: Copy New Files

Copy these files to your project:
- `core/llm_manager.py`
- `core/prompt_manager.py`
- `core/memory_manager.py`
- `agents/base_agent.py`
- `agents/router_agent.py`
- `agents/specialized_agents.py`
- `agents/orchestrator.py`

### Step 3: Update Imports

Your existing imports like:
```python
from tools import (
    identify_shopper,
    search_catalog,
    ...
)

from agent import run_agent
```

Become:
```python
from agents import get_orchestrator
from core import get_memory_manager
```

---

## Phase 2: Update LLM Provider Integration

### Old Code (Single Provider)
```python
# agent.py
from anthropic import Anthropic

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

def run_agent(user_message, conversation_history):
    # Always uses Claude
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        messages=messages,
        tools=TOOLS
    )
```

### New Code (Per-Agent Config)
```python
# Now handled by LLMManager + Orchestrator
# Each agent is configured independently in .config/llm_config.json

# In your admin UI:
llm_manager.set_agent_model("discovery", "openai", "gpt-4o")
llm_manager.set_agent_model("checkout", "anthropic", "claude-opus")

# Runtime integration:
orchestrator = get_orchestrator()
result = await orchestrator.process_user_input(user_message)
```

---

## Phase 3: Migrate Tools

### Old Structure
```python
# tools.py - All tools in one place
TOOLS = [
    {
        "name": "identify_shopper",
        "description": "...",
        "input_schema": {...}
    },
    # ... all 13 tools here
]

def identify_shopper(social_handle):
    # Implementation
    pass

def search_catalog(query):
    # Implementation
    pass
```

### New Structure
```python
# Tools are now scoped per agent
# agent/base_agent.py - each agent defines its own tools

class IdentityAgent(BaseAgent):
    def _load_tools(self):
        return [
            {"name": "identify_shopper", ...},
            {"name": "get_loyalty_info", ...}
        ]

class DiscoveryAgent(BaseAgent):
    def _load_tools(self):
        return [
            {"name": "search_catalog", ...},
            {"name": "get_product_details", ...},
            # ... discovery-specific tools only
        ]
```

**Migration Step:**
1. Keep tool implementations in a shared `tools.py`
2. Each agent's `_load_tools()` imports and references its subset
3. No breaking changes to existing tool code

---

## Phase 4: Update Prompts

### Old Prompt Structure
```python
# prompts.py
SYSTEM_PROMPT = """You are CurateAI, a shopping assistant...
 Your role:
 - Help shoppers find products
 - Compare prices
 - Manage carts
 - Track loyalty
 - Process payments
Everything in one ~1000 char prompt.
"""
```

### New Prompt Structure
```python
# config/prompts_config.json - now 8 sections

{
  "prompt_sections": {
    "system_personality": {
      "section": "SYSTEM PERSONALITY",
      "content": "Global personality..."
    },
    "router_prompt": {
      "section": "ROUTER AGENT",
      "content": "You detect intent..."
    },
    "identity_prompt": {
      "section": "IDENTITY AGENT",
      "content": "You authenticate shoppers..."
    },
    "discovery_prompt": {
      "section": "DISCOVERY AGENT",
      "content": "You search for products..."
    },
    ... more sections
  }
}
```

Each agent's final prompt is a composition:
```
System Personality +
Agent-Specific Prompt +
Memory Context Guidelines +
Safety Guidelines
```

**Migration:**
1. Old `SYSTEM_PROMPT` → split into 8 sections
2. Use `prompt_manager.edit_prompt_section()` to update
3. Changes take effect immediately (no restart!)

---

## Phase 5: Rewrite Agent Processing

### Old Flow
```python
# app.py
user_message = st.chat_input()

if user_message:
    response = run_agent(user_message, conversation_history)
    st.write(response)
    conversation_history.append({"role": "user", ...})
    conversation_history.append({"role": "assistant", ...})
```

### New Flow
```python
# app.py (updated)
import asyncio
from agents import get_orchestrator

user_message = st.chat_input()

if user_message:
    orchestrator = get_orchestrator()
    
    result = asyncio.run(
        orchestrator.process_user_input(
            user_message,
            debug_mode=st.session_state.get("debug_mode", False)
        )
    )
    
    st.write(result["response"])
    st.caption(f"Handled by: {result['agent_name']}")
```

---

## Phase 6: Update Conversation History

### Old Way
```python
# Simple list of messages
conversation_history = [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
]
```

### New Way
```python
# Memory manager handles history

from core import get_memory_manager

memory = get_memory_manager()

# Automatically saved:
memory.add_message("user", user_input)
memory.add_message("assistant", response, agent=AgentType.DISCOVERY)

# Retrieve:
history = memory.get_conversation_history(limit=10)
context = memory.get_recent_context(num_messages=5)
```

---

## Phase 7: Shopping Context Management

### Old Way
```python
# Context scattered in different places
current_shopper = None
cart = {}
loyalty_points = 0

# Manual updates
cart[product_id] = quantity
loyalty_points += earned
```

### New Way
```python
# Centralized context management
memory = get_memory_manager()

# Update context
memory.update_shopping_context(
    shopper_id="@priya_styles",
    loyalty_tier="Gold",
    reward_points=650
)

# Add to cart
memory.add_cart_item(
    product_id="prod_123",
    product_name="Red Dress",
    price=1299.99,
    quantity=1
)

# Get summary
summary = memory.shopping_context
```

---

## Phase 8: Admin Panel Updates

### Old Admin Panel
```python
# pages/admin.py - Basic config
- API Keys
- Active Provider
- Tests
- Guides
```

### New Admin Panel (Required)
```python
# pages/admin.py - Comprehensive
- ✅ API Keys (same)
- ✅ Active Provider per Agent (NEW)
- ✅ Prompt Editor for all 8 sections (NEW)
- ✅ Agent Configuration (NEW)
- ✅ Flow Visualizer (NEW)
- ✅ Routing Statistics (NEW)
- ✅ Session Export (NEW)
```

See `example_admin_pages.py` for implementation.

---

## Phase 9: Error Handling & Fallbacks

### Old Error Handling
```python
try:
    response = run_agent(message)
except Exception as e:
    st.error("Agent error")
```

### New Error Handling
```python
result = await orchestrator.process_user_input(message)

if result["status"] == "error":
    st.error(result.get("error", "Unknown error"))
    # Agent already tried to handle gracefully
else:
    st.write(result["response"])
```

Built-in fallbacks:
- Router fails → keyword matching fallback
- Agent fails → error message + suggest alternative
- LLM fails → graceful degradation

---

## Phase 10: Testing & Validation

### Test Structure

```python
# tests/test_orchestrator.py
import asyncio
from agents import get_orchestrator

async def test_routing():
    orchestrator = get_orchestrator()
    
    # Test intent detection
    result = await orchestrator.process_user_input(
        "@priya_styles show me red dresses"
    )
    
    assert result["agent_id"] == "discovery"
    assert result["status"] == "success"

async def test_all_agents():
    orchestrator = get_orchestrator()
    
    test_cases = [
        ("I'm @rohan_fits", "identity"),
        ("Show me jeans", "discovery"),
        ("How much?", "pricing"),
        ("Tell me about rewards", "loyalty"),
        ("Add to cart", "checkout")
    ]
    
    for message, expected_agent in test_cases:
        result = await orchestrator.process_user_input(message)
        assert result["agent_id"] == expected_agent

# Run tests
if __name__ == "__main__":
    asyncio.run(test_routing())
    asyncio.run(test_all_agents())
```

---

## Phase 11: Backward Compatibility

### Keep These Working
- ✅ Existing tools (search_catalog, add_to_cart, etc.)
- ✅ Mock data (shoppers.json, catalog.csv, prices.json)
- ✅ Streamlit UI layout
- ✅ Chat message format
- ✅ API keys from .env

### What Can Change Safely
- Agent implementation (hidden from users)
- Prompts (configurable, no restart)
- LLM provider per agent (configurable)
- Routing logic (internal)

---

## Phase 12: Deployment Checklist

- [ ] Core modules created (llm_manager, prompt_manager, memory_manager)
- [ ] All agents implemented (Router + 5 specialists)
- [ ] Orchestrator working
- [ ] Existing tools integrated with new agents
- [ ] Admin panel updated with new tabs
- [ ] Flow visualizer implemented
- [ ] Error handling tested
- [ ] Session export working
- [ ] Backward compatibility verified
- [ ] Full test suite passing
- [ ] Documentation updated

---

## Rollback Plan

If you need to revert:

```python
# Keep old system alongside new one
# Route based on feature flag

USE_NEW_SYSTEM = os.getenv("USE_MULTI_AGENT", "false") == "true"

if USE_NEW_SYSTEM:
    result = await orchestrator.process_user_input(message)
else:
    result = old_run_agent(message, conversation_history)
```

Then gradually migrate users to new system.

---

## Performance Considerations

### Old System
- Single agent processes all intents
- All tools available (larger LLM context)
- One API call per message

### New System
- **Pros:**
  - Specialized agents = better accuracy
  - Targeted tools = smaller context
  - Cheaper models for simple tasks
  - Parallelizable (future enhancement)

- **Cons:**
  - 2-3 API calls per message (Router + Agent)
  - Small latency increase
  - More complex debugging

**Optimization Strategies:**
1. Cache router decisions
2. Use cheaper models for router
3. Batch similar requests
4. Pre-warm agents

---

## Cost Analysis

### Example Monthly Costs (100k messages)

**Old System:**
- 100k messages × Claude @ $0.003 = $300/month

**New System:**
- 100k Router decisions × Claude @ $0.0001 = $10/month
- 30k Discovery × GPT-4o @ $0.005 = $150/month
- 30k Pricing × Claude @ $0.001 = $30/month
- 20k Checkout × Claude @ $0.001 = $20/month
- 20k Identity × Gemini @ $0.0001 = $2/month

**Total: $212/month** (29% savings!)

Cost reduction comes from:
- Using cheaper models for simple tasks
- Router uses minimal tokens
- Specialized prompts are more efficient

---

## Troubleshooting

### Problem: Router sends to wrong agent

**Solution:**
- Check `INTENT_KEYWORDS` in router_agent.py
- Add more specific keywords
- Adjust confidence thresholds

### Problem: Agent doesn't have required tool

**Solution:**
- Check agent's `_load_tools()` method
- Tool implement in tools.py
- Update agent to include tool

### Problem: Slow response times

**Solution:**
- Use cheaper models for router
- Cache router decisions
- Enable parallel processing (future)

### Problem: Prompt not updating

**Solution:**
- Verify file saved to `.config/prompts_config.json`
- Restart agent (reinitialize from manager)
- Check file permissions

---

## Support & References

- Architecture: See `docs/ARCHITECTURE.md`
- Quick Start: See `docs/QUICK_START_MULTI_AGENT.md`
- Code Examples: See `example_integration_streamlit.py`
- API Reference: See each module's docstrings

---

## Next Steps After Migration

1. **Monitor & Optimize**
   - Track routing accuracy
   - Measure response times
   - Calculate actual costs

2. **Enhance**
   - Add more specialized agents
   - Implement image/OCR pipeline
   - Add function calling for specific domains

3. **Scale**
   - Parallel agent processing
   - Distributed memory (Redis)
   - Load balancing across multiple instances

4. **Improve**
   - Collect user feedback
   - Retrain router with real data
   - Fine-tune prompts based on patterns
