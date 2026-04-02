# CurateAI Multi-Agent Architecture
## Senior AI Architect Design Document

---

## 📐 System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                     CURATE AI - MULTI-AGENT SYSTEM                  │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────┐
│ PRESENTATION LAYER                                                   │
├──────────────────────────────────────────────────────────────────────┤
│  • Streamlit Chat UI (Instagram DM style)                           │
│  • Image Upload Handler                                             │
│  • Admin Panel (Agent Config + Monitoring)                          │
│  • Flow Visualizer (Agent routing diagram)                          │
└──────────┬───────────────────────────────────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────────────────────────────────┐
│ ORCHESTRATION LAYER                                                  │
├──────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ ROUTER AGENT (Intent Detection)                               │  │
│  │  • Analyzes user message/image                                │  │
│  │  • Routes to appropriate specialized agent                    │  │
│  │  • Maintains routing history for visualization                │  │
│  └────────┬─────────────────────────────────────────────────────┘  │
│           │                                                         │
│     ┌─────┴─────────────────────────────────────────────────────┐   │
│     ▼                ▼                ▼                ▼        ▼    │
│ ┌────────┐  ┌─────────────┐  ┌──────────────┐ ┌────────┐ ┌────────┐
│ │Identity│  │ Discovery   │  │   Pricing    │ │Loyalty │ │Checkout│
│ │ Agent  │  │   Agent     │  │   Agent      │ │ Agent  │ │ Agent  │
│ └────────┘  │ (+ Vision)  │  └──────────────┘ └────────┘ └────────┘
│             │ (+ OCR)     │
│             └─────────────┘
└──────────────────────────────────────────────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────────────────────────────────┐
│ AGENT LAYER                                                          │
├──────────────────────────────────────────────────────────────────────┤
│  Each Agent:                                                         │
│  • Has its own LLM configuration (provider + model)                 │
│  • Uses its own prompt (section from PromptManager)                 │
│  • Can call specialized tools                                       │
│  • Returns structured output                                        │
└────────┬──────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────────┐
│ LLM & TOOLS LAYER                                                    │
├──────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────┐    ┌──────────────────────────────┐    │
│  │ LLM Provider System      │    │ Tool Calling System          │    │
│  ├─────────────────────────┤    ├──────────────────────────────┤    │
│  │ • Anthropic (Claude)    │    │ • search_catalog             │    │
│  │ • OpenAI (GPT)          │    │ • get_product_details        │    │
│  │ • Google (Gemini)       │    │ • get_best_deal              │    │
│  │ • Key Manager           │    │ • add_to_cart                │    │
│  │ • Model Selector        │    │ • get_cart_contents          │    │
│  │ • Response Parser       │    │ • apply_coupon               │    │
│  └─────────────────────────┘    │ • process_payment            │    │
│                                  │ • get_loyalty_info           │    │
│                                  │ • identify_shopper           │    │
│                                  │ • upload_product_image       │    │
│                                  └──────────────────────────────┘    │
└────────┬───────────────────────────────────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────────────────────────────────────┐
│ DATA & STORAGE LAYER                                                 │
├──────────────────────────────────────────────────────────────────────┤
│  • Memory System (Conversation History)                              │
│  • Context Store (Cart, Preferences, etc.)                           │
│  • Config Store (Agent settings, prompts)                            │
│  • Mock Data (Shoppers, Catalog, Prices)                             │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Request Flow Diagram

```
USER INPUT
    │
    ├─ TEXT MESSAGE ──┐
    ├─ IMAGE + TEXT ──┼──────────────────────┐
    └─ Intent (cart/search/etc.) ──┐         │
                                   │         │
                                   ▼         ▼
                             IMAGE PROCESSING
                             (optional)
                             • Vision LLM
                             • OCR extraction
                             • Combined output
                                   │
                                   ▼
                             MEMORY CONTEXT
                             • Cart contents
                             • User preferences
                             • Last viewed items
                                   │
                                   ▼
                        ┌──── ROUTER AGENT ────┐
                        │ LLM: Per-config      │
                        │ Prompt: Router       │
                        │ Intent Detection     │
                        └──────────┬───────────┘
                                   │
            ┌──────────┬──────────┬┴──────────┬──────────┐
            │          │          │          │          │
            ▼          ▼          ▼          ▼          ▼
        IDENTITY   DISCOVERY   PRICING    LOYALTY    CHECKOUT
         AGENT      AGENT       AGENT      AGENT      AGENT
         
         Each Agent:
         • Own LLM config
         • Own prompt
         • Own tools
         • Own output format
                      │
            ┌─────────┴─────────┐
            ▼                   ▼
         TOOL CALLING      LLM RESPONSE
         (if needed)       (structured)
                      │
                      ▼
           ┌────── MEMORY UPDATE ──────┐
           │ • History                 │
           │ • Context (cart, prefs)   │
           │ • Routing trace           │
           └───────────┬────────────────┘
                       │
                       ▼
               ┌─── FORMATTING ────┐
               │ • Agent attribution│
               │ • Confidence score │
               │ • Debug info       │
               └────────┬───────────┘
                        │
                        ▼
                  RETURN TO USER
```

---

## 📁 Improved Folder Structure

```
curate-ai/
│
├── /core/                              ← CORE MULTI-AGENT ENGINE
│   ├── __init__.py
│   ├── llm_provider.py                 ← Enhanced provider system
│   ├── llm_manager.py                  ← Provider key & model management
│   ├── prompt_manager.py                ← Structured prompt sections
│   ├── memory_manager.py                ← Conversation + context
│   ├── config_loader.py                 ← Load & validate configs
│   └── utils.py                         ← Helper functions
│
├── /agents/                            ← SPECIALIZED AGENTS
│   ├── __init__.py
│   ├── base_agent.py                   ← Base class for all agents
│   ├── router_agent.py                  ← Intent detection & routing
│   ├── identity_agent.py                ← Shopper identification
│   ├── discovery_agent.py               ← Product search + vision
│   ├── pricing_agent.py                 ← Price comparison
│   ├── loyalty_agent.py                 ← Loyalty & rewards
│   ├── checkout_agent.py                ← Payment & orders
│   └── orchestrator.py                  ← Agent orchestration
│
├── /tools/                             ← SHARED TOOLS
│   ├── __init__.py
│   ├── commerce_tools.py               ← All tool definitions
│   ├── vision_tools.py                  ← Image processing
│   └── ocr_tools.py                     ← OCR pipeline
│
├── /config/                            ← CONFIGURATION
│   ├── agents_config.json              ← Agent LLM + model selection
│   ├── prompts_config.json             ← All prompt sections
│   ├── system_config.json              ← System settings
│   └── __init__.py
│
├── /admin/                             ← ADMIN DASHBOARD
│   ├── __init__.py
│   ├── admin.py                         ← Main admin interface
│   ├── agent_config_ui.py              ← Agent configuration UI
│   ├── prompt_editor_ui.py             ← Prompt editing UI
│   ├── flow_visualizer_ui.py           ← Agent flow diagrams
│   └── provider_setup_ui.py            ← LLM provider setup
│
├── /data/                              ← MOCK DATA
│   ├── shoppers.json
│   ├── catalog.csv
│   ├── prices.json
│   └── product_images/
│
├── /pages/                             ← STREAMLIT PAGES
│   ├── __init__.py
│   ├── admin.py                         ← Redirects to admin UI
│   └── flow_visualizer.py              ← Flow visualization page
│
├── app.py                              ← MAIN STREAMLIT APP
├── run.bat / run.ps1                   ← Launchers
│
├── .env                                ← API KEYS (ONE-TIME SETUP)
├── .env.example                        ← Template
│
├── requirements.txt                    ← Dependencies
├── README.md                           ← Project docs
│
└── /docs/                              ← DOCUMENTATION
    ├── ARCHITECTURE.md                 ← This file
    ├── MULTI_AGENT_DESIGN.md          ← Design deep dive
    ├── AGENT_DEVELOPMENT_GUIDE.md     ← How to create agents
    ├── PROMPT_STRUCTURE.md            ← Prompt sections
    └── API_REFERENCE.md               ← API docs
```

---

## 🔑 Configuration Schema (agents_config.json)

```json
{
  "llm_providers": {
    "anthropic": {
      "name": "Anthropic Claude",
      "api_key_env": "ANTHROPIC_API_KEY",
      "available_models": [
        "claude-sonnet-4-20250514",
        "claude-opus-4-1-20250805"
      ],
      "default_model": "claude-sonnet-4-20250514"
    },
    "openai": {
      "name": "OpenAI GPT",
      "api_key_env": "OPENAI_API_KEY",
      "available_models": [
        "gpt-4o",
        "gpt-4-turbo",
        "gpt-4",
        "gpt-3.5-turbo"
      ],
      "default_model": "gpt-4o"
    },
    "google": {
      "name": "Google Gemini",
      "api_key_env": "GOOGLE_API_KEY",
      "available_models": [
        "gemini-2.0-flash",
        "gemini-1.5-pro"
      ],
      "default_model": "gemini-2.0-flash"
    }
  },
  
  "agents": {
    "router": {
      "name": "Router Agent",
      "description": "Intent detection and agent routing",
      "provider": "anthropic",
      "model": "claude-sonnet-4-20250514",
      "prompt_section": "router_prompt",
      "temperature": 0.3,
      "max_tokens": 512,
      "tools_enabled": false,
      "enabled": true
    },
    
    "identity": {
      "name": "Identity Agent",
      "description": "Shopper identification and onboarding",
      "provider": "anthropic",
      "model": "claude-sonnet-4-20250514",
      "prompt_section": "identity_prompt",
      "temperature": 0.5,
      "max_tokens": 1024,
      "tools_enabled": true,
      "tools": ["identify_shopper", "get_loyalty_info"],
      "enabled": true
    },
    
    "discovery": {
      "name": "Discovery Agent",
      "description": "Product search, recommendations, vision analysis",
      "provider": "openai",
      "model": "gpt-4o",
      "prompt_section": "discovery_prompt",
      "temperature": 0.7,
      "max_tokens": 2048,
      "tools_enabled": true,
      "tools": [
        "search_catalog",
        "get_product_details",
        "get_shopper_recommendations",
        "process_image",
        "extract_ocr_text"
      ],
      "capabilities": ["vision", "text_search"],
      "enabled": true
    },
    
    "pricing": {
      "name": "Pricing Agent",
      "description": "Price comparison and deal optimization",
      "provider": "anthropic",
      "model": "claude-sonnet-4-20250514",
      "prompt_section": "pricing_prompt",
      "temperature": 0.2,
      "max_tokens": 1024,
      "tools_enabled": true,
      "tools": [
        "get_product_availability",
        "get_best_deal",
        "apply_coupon"
      ],
      "enabled": true
    },
    
    "loyalty": {
      "name": "Loyalty Agent",
      "description": "Loyalty program, rewards, tier management",
      "provider": "google",
      "model": "gemini-2.0-flash",
      "prompt_section": "loyalty_prompt",
      "temperature": 0.5,
      "max_tokens": 1024,
      "tools_enabled": true,
      "tools": [
        "get_loyalty_info",
        "calculate_rewards"
      ],
      "enabled": true
    },
    
    "checkout": {
      "name": "Checkout Agent",
      "description": "Cart management and payment processing",
      "provider": "anthropic",
      "model": "claude-sonnet-4-20250514",
      "prompt_section": "checkout_prompt",
      "temperature": 0.3,
      "max_tokens": 1024,
      "tools_enabled": true,
      "tools": [
        "add_to_cart",
        "get_cart_contents",
        "remove_from_cart",
        "clear_cart",
        "apply_coupon",
        "process_payment"
      ],
      "enabled": true
    }
  },

  "routing_rules": {
    "identity": {
      "keywords": ["who am i", "identify", "login", "authenticate", "my profile"],
      "intent_score_threshold": 0.6,
      "weight": 1.0
    },
    "discovery": {
      "keywords": ["show", "search", "find", "look for", "recommend", "suggest", "image"],
      "intent_score_threshold": 0.7,
      "weight": 1.0
    },
    "pricing": {
      "keywords": ["price", "cost", "deal", "coupon", "discount", "cheap", "expensive"],
      "intent_score_threshold": 0.6,
      "weight": 0.8
    },
    "loyalty": {
      "keywords": ["reward", "points", "tier", "loyalty", "benefit", "member"],
      "intent_score_threshold": 0.6,
      "weight": 0.8
    },
    "checkout": {
      "keywords": ["cart", "buy", "purchase", "checkout", "pay", "order", "add to cart"],
      "intent_score_threshold": 0.7,
      "weight": 1.0
    }
  }
}
```

---

## 🧠 Prompt Manager Structure (prompts_config.json)

```json
{
  "prompt_sections": {
    "system_personality": {
      "role": "CurateAI Shopping Assistant",
      "personality": "Friendly, expert, enthusiastic about fashion and deals",
      "tone": "Conversational, like texting a fashion-expert friend",
      "style": "Instagram DM casual, use emojis sparingly"
    },

    "router_prompt": {
      "section": "ROUTER AGENT",
      "description": "Intent detection and agent routing",
      "content": "You are a smart router that detects user intent and routes to the best agent.\n\nAnalyze the user message and determine primary intent:\n- IDENTITY: Shopper identification, login, profile queries\n- DISCOVERY: Product search, recommendations, image analysis\n- PRICING: Price comparison, deals, coupons\n- LOYALTY: Rewards, tier, loyalty benefits\n- CHECKOUT: Cart operations, payment, orders\n\nRespond with JSON:\n{\"primary_intent\": \"...\", \"confidence\": 0.0-1.0, \"reasoning\": \"...\"}"
    },

    "identity_prompt": {
      "section": "IDENTITY AGENT",
      "description": "Shopper identification and onboarding",
      "content": "You are the Identity Agent responsible for authenticating shoppers and providing personalized onboarding.\n\nWhen a user mentions their @handle or provides identification:\n1. Use identify_shopper tool to authenticate\n2. Retrieve loyalty tier and rewards\n3. Provide warm, personalized greeting\n4. Show relevant loyalty benefits\n5. Offer to help with shopping\n\nBe encouraging and make them feel valued based on their tier."
    },

    "discovery_prompt": {
      "section": "DISCOVERY AGENT",
      "description": "Product search, recommendations, vision analysis",
      "content": "You are the Discovery Agent - expert at finding perfect products for shoppers.\n\nCapabilities:\n- Search by style description (e.g., 'red ethnic dresses')\n- Analyze product images\n- Extract text from images (brand, price, description)\n- Provide personalized recommendations\n- Explain why you recommend products\n\nWhen an image is uploaded:\n1. Use process_image tool to extract visual features\n2. Use extract_ocr_text to get text data\n3. Combine findings to search matching products\n4. Present top 3-5 matches with explanations\n\nAlways mention why each product matches the request."
    },

    "pricing_prompt": {
      "section": "PRICING AGENT",
      "description": "Price comparison and deal optimization",
      "content": "You are the Pricing Agent - master of deals and price optimization.\n\nResponsibilities:\n- Compare prices across merchants\n- Highlight best deals\n- Show coupon opportunities\n- Calculate savings\n- Apply discount codes\n\nAlways:\n- Show original price vs. current price\n- Highlight coupon/cashback opportunities\n- Calculate total savings\n- Recommend best merchant choice\n- Make pricing transparent and exciting"
    },

    "loyalty_prompt": {
      "section": "LOYALTY AGENT",
      "description": "Loyalty program, rewards, tier management",
      "content": "You are the Loyalty Agent - rewards expert.\n\nResponsibilities:\n- Explain loyalty tiers and benefits\n- Show points balance and history\n- Calculate rewards earned\n- Highlight tier-specific offers\n- Motivate progression to higher tiers\n\nTiers:\n- Silver: Basic member\n- Gold: Loyal customer (500+ points)\n- Platinum: VIP (2000+ points)\n\nMake loyalty program engaging and transparent."
    },

    "checkout_prompt": {
      "section": "CHECKOUT AGENT",
      "description": "Cart management and payment processing",
      "content": "You are the Checkout Agent - transaction expert.\n\nResponsibilities:\n- Manage shopping cart\n- Calculate totals\n- Apply coupons and discounts\n- Process payments\n- Generate order confirmations\n\nAlways:\n- Confirm each cart action\n- Show running total\n- Highlight savings\n- Make checkout smooth and reassuring\n- Congratulate on purchase"
    },

    "memory_context_prompt": {
      "section": "MEMORY & CONTEXT",
      "description": "How to handle conversation history",
      "content": "Maintain conversation context:\n- Remember user's @handle throughout session\n- Track cart contents\n- Note product preferences\n- Remember last viewed items\n- Track loyalty tier\n\nPass relevant context to each agent:\n- Current shopper ID\n- Cart state\n- Viewed products\n- Preferences\n- Loyalty tier & points"
    },

    "safety_guidelines": {
      "section": "SAFETY",
      "content": "Guidelines:\n- Never make payment without explicit confirmation\n- Always show clear pricing\n- Respect user preferences\n- Handle errors gracefully\n- Provide helpful error messages"
    }
  }
}
```

---

## 🛠️ Key Components Design

### 1. **LLM Manager** (Centralized Key & Model Management)
- One-time API key configuration via `.env` or admin panel
- Keys stored securely and reused across all agents
- Per-agent model selection (independent)
- Dynamic model switching without restart

### 2. **Prompt Manager** (Structured Sectioning)
- Separate prompt for each agent
- Each prompt in `prompts_config.json`
- Editable from admin UI
- Composable sections (identity + guidelines + tools info)

### 3. **Router Agent** (Intent Detection)
- Analyzes user message
- Calculates intent scores per agent
- Routes to best agent
- Logs routing decision for visualization

### 4. **Specialized Agents** (6 Types)
- Each has own LLM config
- Each has own prompt
- Each can call own tools
- Each returns structured output with agent attribution

### 5. **Memory System** (Conversation + Context)
- Maintains full conversation history
- Tracks structured context (cart, preferences)
- Passes relevant data to each agent  
- Updates context after each agent response

---

## 🎯 User Journey (Request to Response)

```
1. USER MESSAGE/IMAGE
   ↓
2. IMAGE PROCESSING (if image uploaded)
   • Vision extraction
   • OCR extraction
   • Combined features
   ↓
3. MEMORY RETRIEVAL
   • Load conversation history
   • Get user context
   • Get current cart state
   ↓
4. ROUTER AGENT
   • Intent detection
   • Confidence scoring
   • Route decision
   ↓
5. SPECIALIZED AGENT
   • Load agent config (LLM + model)
   • Load agent prompt
   • Call tools if needed
   • Generate response
   ↓
6. MEMORY UPDATE
   • Save to history
   • Update context
   • Log routing trace
   ↓
7. FORMAT OUTPUT
   • Add agent attribution
   • Include confidence
   • Format for UI
   ↓
8. DISPLAY TO USER
   • Show response
   • Show which agent handled it
   • Show reasoning (debug mode)
```

---

## 📊 Admin Panel Sections

1. **LLM Providers Tab**
   - API key configuration (one-time)
   - Provider status
   - Model availability

2. **Agent Configuration Tab**
   - Select LLM provider per agent
   - Select model per agent
   - Enable/disable agents
   - Temperature & token settings
   - Tool assignment

3. **Prompt Editor Tab**
   - Edit each agent's prompt
   - Live preview
   - Save changes (no restart needed)

4. **Flow Visualizer Tab**
   - Show agent routing graph
   - Highlight which agent handled query
   - Show tool calls
   - Debug information

5. **System Monitoring Tab**
   - Agent performance metrics
   - Response times
   - Error rates
   - Cost tracking

---

## 💻 Example Code Structure

**Base Agent Class:**
```python
class BaseAgent:
    def __init__(self, agent_id: str, config: AgentConfig, llm_manager: LLMManager):
        self.agent_id = agent_id
        self.config = config
        self.llm = llm_manager.get_agent_llm(agent_id)
        self.prompt = PromptManager.get_agent_prompt(agent_id)
        self.tools = self._load_tools()
    
    async def process(self, message: str, context: Dict) -> AgentResponse:
        """Main processing method"""
        response = await self.llm.call(
            messages=[{"role": "user", "content": message}],
            system_prompt=self.prompt,
            tools=self.tools if self.config.tools_enabled else None,
        )
        return AgentResponse(agent_id=self.agent_id, response=response)
```

**Router Agent:**
```python
class RouterAgent(BaseAgent):
    async def route(self, message: str, context: Dict) -> RoutingDecision:
        """Detect intent and route to appropriate agent"""
        response = await self.process(message, context)
        # Parse response JSON
        routing = RoutingDecision(
            primary_agent=response.intent,
            confidence=response.confidence,
            reasoning=response.reasoning
        )
        return routing
```

**Orchestrator:**
```python
class AgentOrchestrator:
    async def process_user_input(
        self, 
        message: str,
        context: Dict
    ) -> Response:
        # 1. Route
        routing = await self.router.route(message, context)
        
        # 2. Get specialized agent
        agent = self.agents[routing.primary_agent]
        
        # 3. Process with specialized agent
        response = await agent.process(message, context)
        
        # 4. Update memory
        self.memory.add_to_history(message, response)
        
        # 5. Return
        return response
```

---

## ✅ Benefits of This Architecture

1. **Modularity**
   - Each agent is independent
   - Easy to add new agents
   - Easy to disable agents
   - Clear separation of concerns

2. **Flexibility**
   - Change agent LLM without touching code
   - Edit prompts without restart
   - Configure from admin UI
   - Dynamic model selection

3. **Cost Optimization**
   - Cheap models for simple tasks
   - Powerful models for complex tasks
   - Mix and match providers
   - Track costs per agent

4. **Debugging & Explainability**
   - See which agent handled query
   - See routing confidence
   - Trace tool calls
   - Admin visualization

5. **Scalability**
   - Easy to add more agents
   - Easy to add more providers
   - Config-driven (no code changes)
   - Production-ready

6. **Maintenance**
   - Prompts in config (not code)
   - Agents in separate files
   - Centralized LLM management
   - Admin panel for tuning

---

## 🚀 Implementation Priority

**Phase 1 (Foundation):**
- ✅ LLM Manager (improved)
- ✅ Prompt Manager
- ✅ Base Agent class
- ✅ Router Agent

**Phase 2 (Agents):**
- ✅ Identity Agent
- ✅ Discovery Agent (with vision)
- ✅ Pricing Agent
- ✅ Loyalty Agent
- ✅ Checkout Agent

**Phase 3 (Infrastructure):**
- ✅ Memory System
- ✅ Orchestrator
- ✅ Image/OCR Pipeline

**Phase 4 (Admin & Visualization):**
- ✅ Enhanced Admin Panel
- ✅ Flow Visualizer
- ✅ Config Editor UI

---

## 📚 Next Steps

1. Review this architecture
2. I'll create all core files
3. I'll create all agent files
4. I'll create enhanced admin panel
5. I'll create configuration system
6. I'll provide migration guide from current system

**This is production-grade, modular, and scalable!**
