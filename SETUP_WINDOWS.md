# CurateAI Setup Guide for Windows

## ✅ What's been done:

1. ✓ Python 3.11.9 installed to `C:\Program Files\Python311\`
2. ✓ Virtual environment created at `curate-ai\venv\`
3. ✓ Dependencies installed
4. ✓ `.env` file created (ready for API key)
5. ✓ Launcher scripts created

---

## 🚀 Running CurateAI

### Option 1: Using Batch Script (Easiest)
Simply double-click:
```
curate-ai\run.bat
```

This will:
- Activate the virtual environment
- Install any missing dependencies
- Launch the Streamlit app
- Open it in your browser at `http://localhost:8501`

### Option 2: Using PowerShell Script
```powershell
.\\curate-ai\\run.ps1
```

### Option 3: Manual Command Line
```powershell
cd C:\Users\ACER\Downloads\CURATER\curate-ai
.\venv\Scripts\Activate.ps1
streamlit run app.py
```

---

## 📋 Before First Run:

**1. Add your Anthropic API Key**

Edit `curate-ai\.env`:
```
ANTHROPIC_API_KEY=sk-ant-YOUR_ACTUAL_KEY_HERE
```

Get your key from: https://console.anthropic.com/

**2. Verify file structure:**
```
curate-ai/
├── app.py
├── agent.py
├── tools.py
├── prompts.py
├── venv/                 ← Created by us
├── data/
│   ├── shoppers.json
│   ├── catalog.csv
│   └── prices.json
├── .env                  ← Created with placeholder
├── run.bat              ← Created for you
├── run.ps1              ← Created for you
└── requirements.txt
```

---

## 🧪 Verify Setup (Optional)

In PowerShell:
```powershell
cd C:\Users\ACER\Downloads\CURATER\curate-ai
.\venv\Scripts\python.exe --version                     # Should show: Python 3.11.9
.\venv\Scripts\python.exe -m pip list                   # Should list packages
.\venv\Scripts\python.exe -c "import streamlit"         # Should run without error
```

---

## 🎮 Using the App

Once running (http://localhost:8501):

1. **Start with a shopper handle:**
   - "Hi! I'm @priya_styles"
   - "Hi, it's @rohan_fits"

2. **Search for products:**
   - "Show me red ethnic dresses"
   - "I want casual jeans"

3. **Explore products:**
   - "Tell me about P001"
   - "What's the best deal?"

4. **Shop:**
   - "Add it to cart"
   - "Show my cart"
   - "Checkout"

5. **Use the sidebar:**
   - Click shopper handles to quick-switch
   - Click "Clear Chat" to start new conversation

---

## 🐛 Troubleshooting

### Error: "ANTHROPIC_API_KEY not found"
→ Edit `.env` file and add your API key

### Error: "ModuleNotFoundError: streamlit"
→ Run: `.\venv\Scripts\pip.exe install streamlit`

### Port 8501 already in use
→ In PowerShell:
```powershell
streamlit run app.py --server.port 8502
```

### App won't start
→ Try manual Python import test:
```powershell
cd C:\Users\ACER\Downloads\CURATER\curate-ai
.\venv\Scripts\python.exe
>>> import streamlit
>>> import anthropic
>>> import pandas
>>> exit()
```

If any import fails, reinstall dependencies:
```powershell
.\venv\Scripts\pip.exe install --upgrade -r requirements.txt
```

---

## 📦 Dependencies Installed

- `anthropic>=0.40.0` - Claude API
- `streamlit>=1.40.0` - Web UI
- `pandas>=2.0.0` - Data handling
- `pillow>=10.0.0` - Image processing
- `python-dotenv>=1.0.0` - Environment variables
- `pytest>=8.0.0` - Testing

---

## 🚀 Next Steps

1. **First Run:**
   ```bat
   curate-ai\run.bat
   ```

2. **Add API Key to `.env`**

3. **Open browser at http://localhost:8501**

4. **Start chatting:** "Hi! I'm @priya_styles"

---

## ❓ Need Help?

### Check the documentation:
- `README.md` - Full project guide
- `product_note.md` - Design & architecture
- `requirements.txt` - All dependencies

### Run tests:
```powershell
cd C:\Users\ACER\Downloads\CURATER\curate-ai
.\venv\Scripts\pytest.exe tests/test_tools.py -v
```

### Manual path if scripts don't work:
```powershell
$pythonPath = "C:\Users\ACER\Downloads\CURATER\curate-ai\venv\Scripts\python.exe"
& $pythonPath -m streamlit run C:\Users\ACER\Downloads\CURATER\curate-ai\app.py
```

---

**Happy Shopping! 🛍️**
