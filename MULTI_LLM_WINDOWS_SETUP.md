# Multi-LLM Setup Guide for Windows

## 🚀 Quick Start (5 minutes)

### Step 1: Install Additional Packages
```powershell
cd C:\Users\ACER\Downloads\CURATER\curate-ai
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Step 2: Update .env File
Edit `.env` and add API keys:

```env
ANTHROPIC_API_KEY=sk-ant-your_key_here
OPENAI_API_KEY=sk-your_key_here
GOOGLE_API_KEY=your_key_here
TOGETHER_API_KEY=your_key_here
```

### Step 3: Launch App
```powershell
streamlit run app.py
```

### Step 4: Open Admin Dashboard
- Click **⚙️ Admin Dashboard** in the sidebar
- Configure providers and test connections

---

## 📋 Getting API Keys

### Anthropic (Claude) - Recommended
1. Go to: https://console.anthropic.com/account/keys
2. Sign in with your account
3. Click **Create Key**
4. Copy the key starting with `sk-ant-`
5. Paste into `.env`: `ANTHROPIC_API_KEY=sk-ant-...`

### OpenAI (GPT-4 / GPT-3.5)
1. Go to: https://platform.openai.com/account/api-keys
2. Sign in / Create account
3. Click **Create new secret key**
4. Copy the key starting with `sk-`
5. Paste into `.env`: `OPENAI_API_KEY=sk-...`

### Google Gemini
1. Go to: https://aistudio.google.com/app/apikey
2. Click **Get API Key**
3. Create new API key
4. Copy the key
5. Paste into `.env`: `GOOGLE_API_KEY=...`

### Together (Llama)
1. Go to: https://api.together.xyz/
2. Sign up / Login
3. Go to API Keys
4. Create new key
5. Paste into `.env`: `TOGETHER_API_KEY=...`

---

## ⚙️ Admin Dashboard Features

### Access Admin Dashboard
1. Run: `streamlit run app.py`
2. In sidebar, click **⚙️ Admin Dashboard**
3. (Or navigate directly: http://localhost:8501/admin)

### Configure Providers

#### Tab: **API Keys**
- Paste API keys for each provider
- Enable/disable providers
- Select active model per provider
- Keys are encrypted locally

#### Tab: **Active Provider**
- Choose which LLM to use by default
- See current model and status
- Switch providers instantly

#### Tab: **Tests**
- Test connection to any provider
- Verify API key validity
- Troubleshoot issues

#### Tab: **Guides**
- Get links to each provider's console
- View API key format requirements
- Documentation links

---

## 💻 Using Multiple LLMs

### In App (Chat)
Just start chatting! The app uses your active provider.

To switch providers:
1. Go to Admin Dashboard
2. Select different provider in **Active Provider** tab
3. Return to chat - next message uses new provider

### In Python Code
```python
from agent import run_agent

# Use active provider (set in admin)
response, history = run_agent("Hi! I'm @priya_styles", [])

# Use specific provider
response, history = run_agent(
    "Hi! I'm @priya_styles",
    [],
    provider="gpt-4"
)

# Use another provider
response, history = run_agent(
    "Show me red dresses",
    history,
    provider="claude"
)
```

### Check Active Provider
```python
from config import get_active_provider, get_provider_info

provider = get_active_provider()
info = get_provider_info(provider)
print(f"Active: {info['name']}, Model: {info['active_model']}")
```

---

## 📁 Configuration Files

### `.env` - API Keys
Location: `curate-ai\.env`

```env
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
GOOGLE_API_KEY=...
TOGETHER_API_KEY=...
```

**IMPORTANT**: Never commit `.env` to git!

### `.config/llm_config.json` - Settings
Location: `curate-ai\.config\llm_config.json`

Auto-created and contains:
- Active provider
- Enabled/disabled providers
- Model selections
- Temperature settings
- Token limits

**Editing**: Use Admin Dashboard (don't edit manually)

---

## 🔧 Switching Providers

### Method 1: Admin Dashboard (Easiest)
1. Open http://localhost:8501/admin
2. Go to **Active Provider** tab
3. Select provider from dropdown
4. Changes take effect immediately

### Method 2: Command Line
```powershell
cd C:\Users\ACER\Downloads\CURATER\curate-ai
$pythonPath = ".\venv\Scripts\python.exe"

# Set active provider
& $pythonPath -c "
from config import set_active_provider
set_active_provider('gpt-4')
"

# Verify
& $pythonPath -c "
from config import get_active_provider, get_provider_info
p = get_active_provider()
print(f'Active provider: {get_provider_info(p)[\"name\"]}')
"
```

### Method 3: Direct Config Edit (Advanced)
Edit `curate-ai\.config\llm_config.json`:

```json
{
  "active_provider": "gpt-4",
  ...
}
```

Then restart app.

---

## 🧪 Testing Providers

### In Admin Dashboard
1. Go to **Tests** tab
2. Select provider from dropdown
3. Click **🔗 Test Connection**
4. See result: ✓ Ready or ✗ Error

### In PowerShell
```powershell
cd C:\Users\ACER\Downloads\CURATER\curate-ai
$pythonPath = ".\venv\Scripts\python.exe"

& $pythonPath -c "
from llm_adapter import LLMAdapter

providers = ['claude', 'gpt-4', 'gpt-3.5', 'gemini', 'llama']
for p in providers:
    success, msg = LLMAdapter.test_provider_connection(p)
    status = '✓' if success else '✗'
    print(f'{status} {p}: {msg}')
"
```

### Check Configuration
```powershell
$pythonPath = ".\venv\Scripts\python.exe"

& $pythonPath -c "
from config import get_all_config
import json

config = get_all_config()
print('Active provider:', config['active_provider'])
print('\nProviders:')
for p, c in config['providers'].items():
    enabled = '✓' if c['enabled'] else '✗'
    has_key = '✓' if c['api_key'] else '✗'
    print(f'  {enabled} {p}: {c[\"name\"]} (Key: {has_key})')
"
```

---

## 🐛 Troubleshooting

### Error: "No module named 'openai'"
```powershell
cd C:\Users\ACER\Downloads\CURATER\curate-ai
.\venv\Scripts\pip.exe install openai google-generativeai together
```

### Error: "No API key configured"
1. Edit `.env` file
2. Add API key for that provider
3. Save file
4. Restart app or go to Admin → API Keys → Save

### Error: "Provider not enabled"
1. Go to Admin Dashboard
2. Go to **API Keys** tab
3. Find the provider
4. Click **Enable**
5. Return to chat

### Error: "Connection test failed"
1. Verify API key is correct
2. Check internet connection
3. Go to https://status.anthropic.com or equivalent
4. Try different provider

### Error: "ModelNotFoundError"
1. Provider model might be unavailable
2. Go to Admin Dashboard → API Keys
3. Select different model from dropdown
4. Click save

### Configuration got corrupted
1. Delete `.config\llm_config.json`
2. Restart app (auto-recreates with defaults)
3. Reconfigure in Admin Dashboard

---

## 📊 Provider Comparison

| Feature | Claude | GPT-4 | GPT-3.5 | Gemini | Llama |
|---------|--------|-------|---------|---------|-------|
| Speed | ⚡⚡ | ⚡ | ⚡⚡⚡ | ⚡⚡ | ⚡ |
| Accuracy | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| Cost/1K tokens | $3 | $10-30 | $0.50 | $1.50 | $0.50 |
| Tool Support | ✅ | ❌ | ❌ | ❌ | ❌ |
| Setup Difficulty | Easy | Easy | Easy | Medium | Hard |
| Recommended | ✅ | ✅ | ✅ | ⭕ | ⭕ |

---

## 📚 Documentation

- **MULTI_LLM_GUIDE.md** - Detailed configuration guide
- **README.md** - Project overview
- **SETUP_WINDOWS.md** - Basic setup instructions

---

## 🎯 Next Steps

1. ✅ Install packages: `pip install -r requirements.txt`
2. ✅ Get API keys from providers
3. ✅ Add keys to `.env`
4. ✅ Run app: `streamlit run app.py`
5. ✅ Test providers in Admin Dashboard
6. ✅ Start shopping with your chosen LLM!

---

**Questions? Check the documentation or test connections in Admin Dashboard!** 🛍️🤖
