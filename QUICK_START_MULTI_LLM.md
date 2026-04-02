# 🚀 Multi-LLM Quick Start Guide

Get CurateAI with 5 LLM providers running in **10 minutes**

---

## ⚡ 5-Minute Setup

### 1️⃣ Update Dependencies (2 min)
```powershell
cd C:\Users\ACER\Downloads\CURATER\curate-ai
.\venv\Scripts\pip.exe install -r requirements.txt
```

### 2️⃣ Get API Keys (2 min)
Visit these links and grab your free API keys:

| Provider | Link | Format |
|----------|------|--------|
| **Claude** (Recommended) | https://console.anthropic.com/account/keys | `sk-ant-...` |
| **GPT-4** | https://platform.openai.com/account/api-keys | `sk-...` |
| **Gemini** | https://aistudio.google.com/app/apikey | Long string |
| **Llama** | https://api.together.xyz/ | Token |

### 3️⃣ Edit .env File (1 min)
Edit `curate-ai\.env` and paste keys:
```env
ANTHROPIC_API_KEY=sk-ant-your_key_here
OPENAI_API_KEY=sk-your_key_here
GOOGLE_API_KEY=your_key_here
TOGETHER_API_KEY=your_key_here
```

Save and close.

### 4️⃣ Launch App (1 min)
```powershell
streamlit run app.py
```

Browser opens → You're done! 🎉

---

## 📱 First Use Flow

### In Chat App:
1. Type: `"Hi! I'm @priya_styles"`
2. App responds using **Claude** (default)
3. Chat normally: `"Show me red dresses"`

### In Admin Dashboard:
1. Click ⚙️ **Admin Dashboard** in sidebar
2. You see all 5 providers
3. Some have green ✓ (configured), some red ✗ (need key)
4. Click **API Keys** tab
5. **Tests** tab → Test any provider
6. **Active Provider** tab → Switch which one to use
7. Next message in chat uses new provider!

---

## 🎯 Example Session

```
STEP 1: Start App
$ streamlit run app.py
→ Opens http://localhost:8501

STEP 2: Chat with Claude (default)
User: "Hi! I'm @priya_styles"
Agent (Claude): "Hey Priya! Welcome back! 👋 Your loyalty: Gold..."

STEP 3: Switch to GPT-4
- Click ⚙️ Admin Dashboard
- Go to "Active Provider" tab
- Select "GPT-4 (OpenAI)"
- Click back to chat

STEP 4: Chat with GPT-4
User: "Show me ethnic wear"
Agent (GPT-4): "Here are some options from our catalog..."

STEP 5: Test Different Providers
- Admin → Tests tab
- Try each provider
- See which one is fastest/best for your use case

STEP 6: Compare Responses
- Use Claude for complex reasoning (best quality)
- Use GPT-3.5 for speed + budget
- Use GPT-4 for accuracy
- Try Gemini or Llama for variety
```

---

## 🔧 Provider Selection Guide

### For Beginners: **Claude** ✅
- Best all-around choice
- Only one with native tool support
- Recommended for production
- Good balance of speed/quality/cost

### For OpenAI Fans: **GPT-4** ⭐
- Highest quality responses
- Most expensive but best reasoning
- Good for complex queries
- Slightly slower than Claude

### For Budget-Conscious: **GPT-3.5** 💰
- Fastest & cheapest
- Good enough for most tasks
- Perfect for high-volume use
- Trade some quality for speed

### For Experimentation: **Gemini** or **Llama** 🧪
- Try different approaches
- See how different models respond
- Good for A/B testing
- Newer technology

---

## 📋 Checklist

- [ ] Installed dependencies: `pip install -r requirements.txt`
- [ ] Got API keys from at least one provider
- [ ] Edited `.env` with API keys
- [ ] Ran `streamlit run app.py`
- [ ] Chatted with default provider (Claude)
- [ ] Opened Admin Dashboard (⚙️ button)
- [ ] Tested at least one provider
- [ ] Switched to different provider
- [ ] Verified new provider works in chat

---

## 🆘 Quick Fixes

| Problem | Solution |
|---------|----------|
| "ModuleNotFoundError: openai" | Run: `pip install -r requirements.txt` |
| "No API key configured" | Edit `.env`, add key, restart app |
| "Provider disabled" | Admin → API Keys → Click Enable |
| "Connection test failed" | Check API key is correct in `.env` |
| "Config corrupted" | Delete `.config\llm_config.json`, restart |

---

## 🎓 What Happens Behind the Scenes

1. **You click Admin Dashboard** → Opens `pages/admin.py` Streamlit page
2. **You add API key** → Saved to `.config/llm_config.json`
3. **You set active provider** → Stored in `active_provider` field
4. **You chat** → `app.py` calls `agent.py` → `llm_adapter.py` routes to correct provider
5. **Provider responds** → Text extracted and shown in chat

---

## 📚 Files to Know

| File | Purpose |
|------|---------|
| `app.py` | Main chat interface |
| `pages/admin.py` | Configuration dashboard |
| `config.py` | Settings management |
| `llm_adapter.py` | Provider switching logic |
| `agent.py` | Agent with multi-LLM support |
| `.env` | Your secret API keys |
| `.config/llm_config.json` | Provider settings |

---

## 🚀 Next Level (Optional)

### Use in Python Code
```python
from agent import run_agent

# Chat with Claude
response1, history = run_agent("Hi!", [])

# Switch to GPT-4 mid-conversation
response2, history = run_agent("Show me jeans", history, provider="gpt-4")

# Back to Claude
response3, history = run_agent("Add to cart", history, provider="claude")
```

### Programmatic Provider Switching
```python
from config import set_active_provider

# Use GPT-4 for all subsequent calls
set_active_provider("gpt-4")

# Or check what's active
from config import get_active_provider
print(get_active_provider())  # "gpt-4"
```

### Test All Providers
```python
from llm_adapter import LLMAdapter

providers = LLMAdapter.get_available_providers()
for p in providers:
    print(f"{p['name']}: {'✓' if p['enabled'] else '✗'}")
```

---

## 💡 Pro Tips

1. **Start with Claude** - Most reliable, always works
2. **Use Admin Dashboard** - Most user-friendly way to manage
3. **Test providers** - Use Tests tab to verify setup
4. **Export config** - Admin → Settings → Export for backup
5. **Monitor speed** - Each provider has different response times
6. **Compare quality** - Ask same question to different providers
7. **Use budget models** - GPT-3.5 for simple queries
8. **Keep keys secret** - Never commit `.env` to git

---

## 🎉 Success Indicators

✅ You've succeeded when:
- [ ] Streamlit app opens at http://localhost:8501
- [ ] You can chat with @priya_styles via Claude
- [ ] Admin Dashboard shows your configured providers
- [ ] Test Connection shows ✓ for at least one provider
- [ ] You can switch providers and get different responses

---

## 🔗 Quick Links

- **Admin Dashboard**: http://localhost:8501/admin
- **Chat**: http://localhost:8501/
- **Anthropic Console**: https://console.anthropic.com/
- **OpenAI Console**: https://platform.openai.com/
- **Google AI Studio**: https://aistudio.google.com/

---

## 📞 Help

1. **Check Admin Dashboard → Guides tab** - Links to all providers
2. **Read MULTI_LLM_GUIDE.md** - Comprehensive documentation
3. **Look at MULTI_LLM_WINDOWS_SETUP.md** - Windows-specific help
4. **Test each provider** - Admin → Tests tab
5. **Check `.config/llm_config.json`** - See current configuration

---

**That's it! You now have a multi-LLM shopping assistant. Enjoy! 🛍️🤖**

Questions? The Admin Dashboard has built-in guides for each provider.
