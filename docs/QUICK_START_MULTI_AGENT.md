# Multi-Agent Architecture - Quick Start Guide

## 🚀 Getting Started

### 1. Basic Usage

```python
from agents import get_orchestrator
from core import get_memory_manager

# Get the orchestrator
orchestrator = get_orchestrator()

# Process a user message
result = await orchestrator.process_user_input(
    "I'm @priya_styles and want to find red ethnic dresses"
)

# Result contains:
# {
#     "response": "User-facing message",
#     "agent_id": "identity" or "discovery",
#     "agent_name": "Identity Agent" or "Discovery Agent",
#     "confidence": 0.95,
#     "status": "success"
# }
```

### 2. In Streamlit App

```python
import streamlit as st
import asyncio
from agents import get_orchestrator

st.title("CurateAI Multi-Agent")

orchestrator = get_orchestrator()

# User input
user_message = st.chat_input("Type your message...")

if user_message:
    # Process message
    result = asyncio.run(
        orchestrator.process_user_input(
            user_message,
            debug_mode=st.session_state.get("debug_mode", False)
        )
    )
    
    # Display response
    with st.chat_message("assistant"):
        st.write(result["response"])
        if "debug" in result:
            with st.expander("Debug Info"):
                st.json(result["debug"])
```

### 3. Admin Control

```python
# Change agent's LLM model
orchestrator.set_agent_model(
    agent_id="discovery",
    provider="openai",
    model="gpt-4o"
)

# Update agent's prompt
orchestrator.update_prompt(
    agent_id="checkout",
    new_prompt="New custom prompt..."
)

# Get orchestrator status
status = orchestrator.get_orchestrator_status()

# Export session
orchestrator.export_session("session_export.json")
```

---

## 🏗️ Architecture Components

### Router Agent
**Purpose**: Intent detection

```python
from agents import RouterAgent

routing_decision = await router.route("I'm looking for blue jeans")
# {
#     "primary_intent": "DISCOVERY",
#     "confidence": 0.91,
#     "reasoning": "User is searching for products",
#     "selected_agent": "discovery"
# }
```

### Specialized Agents

#### IdentityAgent
```python
# Identifies shoppers by @handle
response = await identity_agent.process("I'm @priya_styles")
# Returns personalized greeting with loyalty info
```

#### DiscoveryAgent
```python
# Searches products and analyzes images
response = await discovery_agent.process("Show me red dresses")
# Returns product recommendations
```

#### PricingAgent
```python
# Compares prices and finds deals
response = await pricing_agent.process("What's the best price?")
# Returns price comparison with coupons
```

#### LoyaltyAgent
```python
# Shows rewards and tier benefits
response = await loyalty_agent.process("Tell me about rewards")
# Returns loyalty information
```

#### CheckoutAgent
```python
# Manages cart and payment
response = await checkout_agent.process("Add this to my cart")
# Returns updated cart status
```

---

## 🔧 Configuration

### 1. LLM Manager (Providers)

```python
from core import get_llm_manager

llm_manager = get_llm_manager()

# Set API keys (one-time in .env)
llm_manager.set_api_key("anthropic", "sk-ant-...")
llm_manager.set_api_key("openai", "sk-...")

# Assign models to agents
llm_manager.set_agent_model(
    agent_id="discovery",
    provider="openai",
    model="gpt-4o"
)

# Get validation status
validation = llm_manager.validate_setup()
# {"anthropic": True, "openai": True, "google": False}
```

### 2. Prompt Manager

```python
from core import get_prompt_manager

prompt_manager = get_prompt_manager()

# Get agent prompt
discovery_prompt = prompt_manager.get_agent_prompt("discovery")

# Edit prompt section
prompt_manager.edit_prompt_section(
    "discovery_prompt",
    "New prompt content..."
)

# List all sections
sections = prompt_manager.list_prompt_sections()
```

### 3. Memory Manager

```python
from core import get_memory_manager

memory = get_memory_manager()

# Add to cart
memory.add_cart_item(
    product_id="prod_123",
    product_name="Red Dress",
    price=1299.99,
    quantity=1
)

# Get context summary
summary = memory.get_shopping_context_summary()

# Export session
memory.export_session("session.json")

# Clear for new session
memory.clear_history()
```

---

## 📊 Admin Panel Features

### 1. LLM Provider Configuration
- Set API keys (one-time setup)
- View provider status
- List available models
- Test connections

### 2. Agent Configuration
- Select provider per agent
- Choose model per agent
- Set temperature and max tokens
- Enable/disable agents
- Assign tools to agents

### 3. Prompt Editor
- Edit each agent's prompt
- 8 separate sections
- Live preview
- Save without restart

### 4. Flow Visualizer
- See which agent handled each query
- View routing confidence
- Trace tool calls
- Export routing history

### 5. System Monitoring
- Agent response times
- Error rates
- Cost tracking
- Session statistics

---

## 🎯 Routing Rules

The Router uses both LLM and keyword-based matching:

```python
# Keywords that trigger each agent
IDENTITY: "who am i", "identify", "login", "@handle"
DISCOVERY: "show", "search", "find", "recommend", "image"
PRICING: "price", "deal", "coupon", "discount", "how much"
LOYALTY: "reward", "points", "tier", "loyalty"
CHECKOUT: "cart", "buy", "purchase", "checkout", "pay"
```

---

## 🛠️ Tool System

Each agent has access to specific tools:

### IdentityAgent Tools
- `identify_shopper` - Auth by @handle
- `get_loyalty_info` - Get loyalty status

### DiscoveryAgent Tools
- `search_catalog` - Product search
- `get_product_details` - Product info
- `get_shopper_recommendations` - Personalized suggestions
- `process_image` - Vision analysis
- `extract_ocr_text` - Text extraction

### PricingAgent Tools
- `get_product_availability` - Multi-merchant pricing
- `get_best_deal` - Find lowest price
- `apply_coupon` - Apply discount codes

### CheckoutAgent Tools
- `add_to_cart` - Add items
- `get_cart_contents` - View cart
- `remove_from_cart` - Remove items
- `clear_cart` - Reset cart
- `process_payment` - Complete purchase

---

## 🔍 Debug Mode

Enable debug mode to see routing decisions:

```python
result = await orchestrator.process_user_input(
    "I'm looking for jeans",
    debug_mode=True
)

# result now includes:
# {
#     "debug": {
#         "routing_decision": {...},
#         "agent_info": {...},
#         "routing_traces": [...]
#     }
# }
```

---

## 📝 Session Export

Export entire session for analysis:

```python
# In code
orchestrator.export_session("session_2024.json")

# Session file contains:
# {
#     "session_summary": {...},
#     "conversation_history": [...],
#     "routing_traces": [...],
#     "final_context": {...}
# }
```

---

## 🔄 Workflow Example

```
User: "I'm @meera_looks and want to see luxury ethnic wear"

1. Router Agent
   ✓ Detects: Identity + Discovery intent
   ✓ Routes: Start with Identity, then Discovery

2. Identity Agent
   ✓ Identifies: @meera_looks
   ✓ Loads: Loyalty = Platinum, Points = 2500
   ✓ Returns: Personalized greeting

3. Discovery Agent  
   ✓ Searches: "luxury ethnic wear" for @meera_looks
   ✓ Gets recommendations: Top 5 products
   ✓ Returns: Product matches

4. Memory Update
   ✓ Saves: Shopper ID, viewed products, context

5. User Sees: Personalized results with agent attribution
```

---

## 🚨 Error Handling

```python
# All agents return consistent responses
response = await agent.process(message)

if response.status == AgentStatus.ERROR:
    print(f"Error: {response.error}")
    # Fallback to discovery agent
else:
    print(f"Success: {response.content}")
```

---

## 🎨 Customization

### Add New Agent

1. Create new class inheriting `BaseAgent`
2. Implement `_load_tools()` and `_parse_response()`
3. Add agent ID to router keywords
4. Add to orchestrator's `_init_agents()`

### Add New Tool

1. Define tool in JSON schema format
2. Implement tool function in tools.py
3. Add tool name to agent's `DEFAULT_TOOLS`
4. Update prompts to mention new tool

### Change Prompts

1. Edit in `prompts_config.json` or admin UI
2. No restart needed!
3. Changes apply immediately to new conversations

---

## 📚 File Structure

```
core/
├── llm_manager.py        # LLM provider management
├── prompt_manager.py     # Structured prompts
└── memory_manager.py     # Conversation + context

agents/
├── base_agent.py         # Base class
├── router_agent.py       # Intent detection
├── specialized_agents.py # 5 specialized agents
└── orchestrator.py       # Master coordinator

admin/
├── agent_config_ui.py    # Agent settings
├── prompt_editor_ui.py   # Prompt editing
└── flow_visualizer_ui.py # Routing visualization
```

---

## ✅ Checklist for Implementation

- [x] LLM Manager (provider abstraction)
- [x] Prompt Manager (8 sections)
- [x] Memory Manager (conversation + context)
- [x] Base Agent (foundation)
- [x] Router Agent (intent detection)
- [x] Specialized Agents (5 types)
- [x] Orchestrator (coordination)
- [ ] Admin Panel UI (Streamlit)
- [ ] Flow Visualizer (Mermaid diagrams)
- [ ] Integration with existing tools
- [ ] Image/OCR pipeline
- [ ] Error handling & fallbacks
- [ ] Testing & validation

---

## 🚀 Next Steps

1. **Integrate with Streamlit**
   - Update app.py to use orchestrator
   - Create new admin pages

2. **Connect to Real LLMs**
   - Implement actual LLM calls in base_agent.py
   - Test with Claude, GPT-4, Gemini

3. **Implement Tools**
   - Connect to real tool functions
   - Add database integrations

4. **Image Processing**
   - Add vision model support
   - Implement OCR pipeline

5. **Testing**
   - Unit tests for each agent
   - Integration tests
   - E2E testing with real users
