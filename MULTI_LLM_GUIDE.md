# Multi-LLM Configuration Guide

CurateAI now supports multiple Large Language Model (LLM) providers. You can easily switch between different providers using the Admin Dashboard.

---

## 🤖 Supported LLM Providers

### 1. **Claude** (Anthropic) - Recommended
- **Models**: Claude Sonnet 4, Claude Opus 4, Claude 3.5 Sonnet
- **Status**: ✅ Fully supported with tool calling
- **Get API Key**: https://console.anthropic.com/account/keys
- **Format**: `sk-ant-XXXXXXXXXXXXXXXXXXXXXXXXXX`

### 2. **GPT-4** (OpenAI)
- **Models**: GPT-4 Turbo, GPT-4, GPT-4 32K
- **Status**: ✅ Supported
- **Get API Key**: https://platform.openai.com/account/api-keys
- **Format**: `sk-XXXXXXXXXXXXXXXXXXXXXXXXXX`

### 3. **GPT-3.5** (OpenAI)
- **Models**: GPT-3.5 Turbo, GPT-3.5 Turbo 16K
- **Status**: ✅ Supported (faster, cheaper)
- **Get API Key**: https://platform.openai.com/account/api-keys
- **Format**: `sk-XXXXXXXXXXXXXXXXXXXXXXXXXX`

### 4. **Gemini** (Google)
- **Models**: Gemini 2.0 Flash, Gemini 1.5 Pro
- **Status**: ✅ Supported
- **Get API Key**: https://aistudio.google.com/app/apikey
- **Format**: `AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXX`

### 5. **Llama 2** (Meta via Together)
- **Models**: Llama 2 70B, Llama 2 13B
- **Status**: ✅ Supported
- **Get API Key**: https://api.together.xyz/
- **Format**: `XXXXXXXXXXXXXXXXXXXXXXXXXX`

---

## 📋 Quick Setup

### Step 1: Get API Keys
Visit each provider's console (links above) and generate API keys for the providers you want to use.

### Step 2: Configure Keys in Admin Dashboard
1. Start CurateAI: `streamlit run app.py`
2. Click **⚙️ Admin Dashboard** in the sidebar
3. Go to **API Keys** tab
4. Enter API keys for each provider you want to use
5. Click **Save Key**

### Step 3: Set Active Provider
1. In Admin Dashboard, go to **Active Provider** tab
2. Select which provider to use by default
3. Click the provider name in the dropdown

### Step 4: Use the App
Start chatting! The app will use your selected active provider.

---

## 🔌 Configuration Files

### `.env` File
Add your API keys to `.env`:

```env
# Anthropic
ANTHROPIC_API_KEY=sk-ant-your_key_here

# OpenAI
OPENAI_API_KEY=sk-your_key_here

# Google
GOOGLE_API_KEY=your_key_here

# Together (Llama)
TOGETHER_API_KEY=your_key_here
```

### Configuration Storage
Provider settings are stored in: `.config/llm_config.json`

This file is auto-created and contains:
- Which providers are enabled/disabled
- Active provider selection
- Active model for each provider
- Temperature and token settings

---

## 🎮 Using the Admin Dashboard

### Tabs Overview

#### **Status Tab**
- View all providers at a glance
- See which are enabled and configured
- Quick overview metrics

#### **API Keys Tab**
- Add/update API keys for each provider
- Enable/disable providers
- Select active model per provider
- View configuration status

#### **Active Provider Tab**
- Select which provider to use by default
- See current active model
- Quick status indicator

#### **Tests Tab**
- Test connection to any provider
- Verify API key validity
- Troubleshoot connectivity issues

#### **Guides Tab**
- Get links to each provider's API console
- View API key format requirements
- Link to documentation

---

## 💻 Programmatic Usage

### Switch Provider in Code

```python
from agent import run_agent

# Use specific provider
response, history = run_agent(
    "Hi! I'm @priya_styles",
    [],
    provider="gpt-4"  # Use GPT-4 instead of default
)
```

### Check Active Provider

```python
from config import get_active_provider, get_provider_info

active = get_active_provider()  # Returns: "claude", "gpt-4", etc.
info = get_provider_info(active)
print(f"Using: {info['name']}")
print(f"Model: {info['active_model']}")
```

### Test Provider Connectivity

```python
from llm_adapter import LLMAdapter

success, message = LLMAdapter.test_provider_connection("gpt-4")
if success:
    print(f"✓ {message}")
else:
    print(f"✗ {message}")
```

### List Available Providers

```python
from llm_adapter import LLMAdapter

providers = LLMAdapter.get_available_providers()
for p in providers:
    print(f"{p['name']}: {'✓' if p['enabled'] else '✗'}")
```

---

## ⚙️ Configuration Management

### Files and Directories

```
curate-ai/
├── config.py                 # Configuration management
├── llm_adapter.py           # LLM provider abstraction
├── agent.py                 # Agent with multi-LLM support
├── .env                     # API keys (create from .env.example)
├── .config/
│   └── llm_config.json      # Provider settings (auto-created)
└── pages/
    └── admin.py             # Admin dashboard
```

### Reset Configuration

In Admin Dashboard → Settings:
- Button: **🔄 Reset to Defaults**
- Restores all providers to initial state
- Keeps API keys unchanged

### Export Configuration

In Admin Dashboard → Settings:
- Button: **📊 Export Configuration**
- Download `curate_ai_config.json`
- Useful for backup/sharing settings

---

## 🔐 Security Notes

1. **Never commit `.env` to git** - Add to `.gitignore`
2. **API keys are stored locally** in `.config/llm_config.json`
3. **Use environment variables** for deployment
4. **Rotate keys regularly** for security
5. **Keep keys confidential** - Don't share with others

---

## 🚀 Performance Comparison

| Provider | Speed | Cost | Quality | Tool Support |
|----------|-------|------|---------|--------------|
| Claude   | ⚡⚡  | $$   | ⭐⭐⭐⭐⭐ | ✅ Native |
| GPT-4    | ⚡    | $$$  | ⭐⭐⭐⭐⭐ | ❌ No |
| GPT-3.5  | ⚡⚡⚡ | $    | ⭐⭐⭐⭐  | ❌ No |
| Gemini   | ⚡⚡  | $    | ⭐⭐⭐⭐  | ❌ No |
| Llama    | ⚡    | $    | ⭐⭐⭐   | ❌ No |

---

## 🐛 Troubleshooting

### "No API key configured"
→ Go to Admin Dashboard → API Keys → Add your API key for that provider

### "Provider not enabled"
→ Go to Admin Dashboard → API Keys → Click **Enable** button

### "Connection test failed"
→ Check if API key is correct
→ Verify internet connection
→ Try another provider

### "LLM configuration issue"
→ Delete `.config/llm_config.json`
→ Restart app - it will recreate with defaults
→ Reconfigure providers

---

## 📚 Additional Resources

- [Anthropic Documentation](https://docs.anthropic.com)
- [OpenAI Documentation](https://platform.openai.com/docs)
- [Google Gemini Docs](https://ai.google.dev/docs)
- [Together API Docs](https://docs.together.ai)

---

## 🤝 Contributing

Want to add another LLM provider?

1. Update `config.py` - Add provider to `DEFAULT_CONFIG`
2. Update `llm_adapter.py` - Add provider case in `_initialize_client()` and `call_llm()`
3. Add testing in `test_tools.py`
4. Update this README

---

**Happy AI Shopping! 🛍️🤖**
