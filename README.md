# CurateAI 🛍️

**AI-powered agentic commerce app** — Take shoppers from product discovery to checkout inside a social chat thread styled like Instagram DMs.

Built with Python + Streamlit + Claude Sonnet 4 with tool-calling.

---

## Quick Start

### Prerequisites
- Python 3.9+
- Anthropic API key ([get one here](https://console.anthropic.com/))

### Setup

1. **Clone & Navigate**
```bash
cd curate-ai
```

2. **Create Virtual Environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure API Key**

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

5. **Run the App**
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## How It Works

### Start a Conversation

1. **Identify Yourself**
   - Type: `Hi! I'm @priya_styles` (or any of the 6 mock shoppers)
   - Agent responds with personalized greeting + loyalty info

2. **Search Products**
   - Type: `Show me red ethnic dresses` or `I want casual wear`
   - Agent searches catalog and shows top results with prices

3. **Get Details**
   - Type: `Tell me about P003`
   - Agent shows full product info + best deal across merchants

4. **Add to Cart**
   - Type: `Add it to cart`
   - Agent auto-selects best merchant deal + confirms

5. **Checkout**
   - Type: `Checkout` or `Buy now`
   - Agent processes payment + sends order confirmation

---

## Mock Shoppers

Try starting with any of these handles:

| Handle | Name | Tier | Rewards |
|--------|------|------|---------|
| `@priya_styles` | Priya Sharma | Gold | 850 points |
| `@rohan_fits` | Rohan Mehta | Silver | 320 points |
| `@meera_looks` | Meera Iyer | Platinum | 2100 points |
| `@dev_casual` | Dev Kapoor | Silver | 150 points |
| `@ananya_chic` | Ananya Singh | Gold | 670 points |
| `@karan_style` | Karan Bhatia | Silver | 480 points |

---

## Project Structure

```
curate-ai/
├── app.py                 # Streamlit UI (Instagram DM-style chat)
├── agent.py               # Claude agent with tool calling
├── tools.py               # 13 commerce tools (search, cart, checkout, etc.)
├── prompts.py             # System prompts for agent
│
├── data/
│   ├── shoppers.json      # 6 mock shopper profiles
│   ├── catalog.csv        # 25 products across 5 categories
│   └── prices.json        # Cross-merchant pricing + coupons
│
├── assets/
│   └── style.css          # Instagram DM-like styling
│
├── tests/
│   └── test_tools.py      # Unit tests for all tools
│
├── requirements.txt       # Python dependencies
├── .env.example          # API key template
├── product_note.md       # Design & architecture notes
└── README.md             # This file
```

---

## Tools Available

The agent can call these 13 tools:

### Discovery
- `search_catalog(style_description, category)` — Find products
- `get_product_details(product_id)` — Full product info
- `get_shopper_recommendations(social_handle)` — Personalized picks

### Pricing
- `get_product_availability(product_id)` — Check merchants
- `get_best_deal(product_id)` — Lowest price across merchants

### Cart Management
- `add_to_cart(social_handle, product_id, quantity, merchant)` — Add items
- `get_cart_contents(social_handle)` — View cart
- `remove_from_cart(social_handle, product_id)` — Remove items
- `clear_cart(social_handle)` — Empty cart

### Checkout
- `apply_coupon(social_handle, coupon_code)` — Apply discount
- `process_payment(social_handle, amount)` — Create order

### Loyalty
- `identify_shopper(social_handle)` — Authenticate shopper
- `get_loyalty_info(social_handle)` — Tier + rewards status

---

## Running Tests

```bash
# Install pytest
pip install pytest

# Run all tests
pytest tests/test_tools.py -v

# Run specific test
pytest tests/test_tools.py::TestCatalog::test_search_catalog -v
```

---

## Conversation Examples

### Example 1: Discovery to Purchase
```
User: Hi! I'm @priya_styles

Agent: Hey Priya! 👋 Welcome back! 
Your loyalty: Gold (850 reward points)
Recent category: Ethnic wear

What are you looking for today?

User: Show me new sarees

Agent: [search_catalog]
Found 3 sarees:
• P003 - Embroidered Saree (₹2499, -20% off)
• P016 - Printed Saree (₹2199)

Which interests you?

User: Tell me about P003

Agent: [get_product_details + get_best_deal]
Embroidered Saree by Biba
₹2499 (was ₹3299)

Best deal: merchant_a
✓ Coupon: FLAT500 (save ₹500)
✓ Cashback: 0
Final price: ₹1999

Add to cart?

User: Yes!

Agent: [add_to_cart]
✅ Added to cart!
Cart total: ₹1999

Ready to checkout?
```

### Example 2: Quick Search
```
User: Casual denim jeans for men

Agent: [search_catalog]
Top picks:
• P002 - Straight Fit Jeans (₹1599)
• P017 - Shorts (₹899)

User: Show me more details on P002

Agent: [get_product_details]
Straight Fit Jeans by HM
Classic dark wash for everyday wear
₹1599 (was ₹2199)

Best price: merchant_b (₹1499)
+ Coupon: EXTRA10 (₹150 off)
Final: ₹1349

User: Add 2 to cart

Agent: ✅ Added 2x Jeans (₹2698 total)
```

---

## Understanding the Agent Flow

```
User Message
    ↓
[SYSTEM PROMPT: CurateAI persona + guidelines]
    ↓
Claude Analyzes Intent
    ↓
Call Tool(s) if Needed
    ├─ search_catalog
    ├─ get_product_details
    ├─ get_best_deal
    ├─ add_to_cart
    └─ process_payment
    ↓
Process Tool Results
    ↓
Generate Conversational Response
    ↓
User Receives Text + Formatted Data
```

---

## Customization

### Change System Prompt
Edit `prompts.py`:
```python
SYSTEM_PROMPT = """Your custom instructions here..."""
```

### Modify Catalog
Edit `data/catalog.csv` to add/remove products.

### Add Mock Shoppers
Edit `data/shoppers.json` to add new profiles.

### Adjust Styling
Edit `assets/style.css` or Streamlit CSS in `app.py`.

### Change Model
In `agent.py`, update the model parameter:
```python
model="claude-opus-4-1-20250805",  # Change this
```

---

## Production Considerations

### Before Going Live:

1. **Connect Real APIs**
   - Replace mock CSV data with live inventory
   - Integrate real payment gateways
   - Add merchant APIs for pricing

2. **Add Authentication**
   - Replace mock shopper lookup with real auth
   - Add OTP verification

3. **Database**
   - Replace in-memory carts with persistent storage
   - Track order history & fulfillment

4. **Scale**
   - Use vector DB for semantic search
   - Add search caching layer
   - Monitor Claude API costs

5. **Compliance**
   - Add PCI-DSS for payments
   - Implement GDPR for data handling
   - Add fraud detection

---

## Troubleshooting

### API Key Error
```
❌ ANTHROPIC_API_KEY not found
```
→ Create `.env` file and add your key

### Module Not Found
```
ModuleNotFoundError: No module named 'anthropic'
```
→ Run `pip install -r requirements.txt`

### CSV Not Found
```
FileNotFoundError: data/catalog.csv
```
→ Ensure you're running from the `curate-ai/` directory

### Streamlit Port Already in Use
```
Port 8501 is already in use
```
→ Run with a different port: `streamlit run app.py --server.port 8502`

---

## Performance Notes

- **First call**: ~2-3 seconds (Claude processing)
- **Subsequent calls**: ~1-2 seconds (cached context)
- **Cart operations**: <100ms (local JSON)
- **Search**: <200ms (CSV filter)

For production, add:
- Search indexing (Elasticsearch, Milvus)
- Response caching (Redis)
- Tool result memoization

---

## Architecture Decisions

### Why Streamlit?
- Rapid prototyping
- Built-in UI components
- Zero-config deployment

### Why Claude Sonnet 4?
- Fast (~1-2s response)
- Good reasoning
- Reliable tool calling
- Cost-effective

### Why Mock Data?
- No API setup required
- Full control over test scenarios
- Easy to modify catalog/shoppers
- Great for demos

---

## Next Steps

- [ ] Add image-based search
- [ ] Integrate real payment gateway
- [ ] Add seller integration
- [ ] Deploy to Streamlit Cloud
- [ ] Add multi-language support
- [ ] Build mobile-optimized version
- [ ] Add analytics dashboard
- [ ] Implement recommendation ML model

---

## License

MIT

---

## Support

For issues or questions:
1. Check [Anthropic API docs](https://docs.anthropic.com)
2. Review `product_note.md` for design details
3. Run tests: `pytest tests/ -v`
4. Check Streamlit logs for errors

---

**Built with ❤️ for social commerce** 🛍️
