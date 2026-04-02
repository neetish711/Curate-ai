# Product Notes

## Design Philosophy

CurateAI is built on the principle of **social commerce in a messaging interface**. Think Instagram DMs but with a shopping agent that understands your style.

---

## Key Features

### 1. **Product Discovery**
- **Natural Language Search**: "Show me red ethnic dresses" ➜ Agent finds matching products
- **Category Filtering**: Can specify category or let agent infer from description
- **Personalized Recommendations**: Based on shopper's loyalty tier and purchase history

### 2. **Price Intelligence**
- **Cross-Merchant Comparison**: Shows prices across merchant_a, merchant_b, merchant_c
- **Smart Deal Detection**: Highlights the best price including coupons & cashback
- **Transparent Pricing**: Shows original price, current price, and savings

### 3. **Loyalty Integration**
- **Tier-Based Benefits**: Silver → Gold → Platinum
- **Reward Points**: Earn on every purchase
- **Exclusive Offers**: Different deals per tier
- **RTO Tracking**: Returns tracking for quality assurance

### 4. **Seamless Checkout**
- **One-Tap Add-to-Cart**: Auto-selects best merchant deal
- **Cart Management**: Add, remove, update quantities
- **Coupon Application**: Apply codes like SAVE10, FLAT200, etc.
- **Instant Order Confirmation**: Order ID + delivery estimate

### 5. **Agent-Powered Conversational Commerce**
- Uses Claude Sonnet 4 for natural language understanding
- Calls tools for real data (search, pricing, cart, payment)
- Maintains conversation context across multiple turns
- Suggests next steps naturally (e.g., "Add to cart?" or "See delivery estimates?")

---

## Data Model

### Shoppers
- 6 mock profiles with varying loyalty tiers and purchase history
- Used to personalize recommendations and show tier-specific benefits

### Catalog
- 25 products across 5 categories
- Each product has name, brand, price, image URL, description, and tags
- Brands: Libas, W for Woman, Biba, Fabindia, HM, Zara India, Nykaa Fashion, Puma, Adidas

### Pricing
- Cross-merchant price comparison for each product
- Includes coupons and cashback per merchant
- Calculated final prices used for "best deal" selection

---

## Tool Architecture

The agent has 13 tools:

1. **identify_shopper** - Authenticate by social handle
2. **search_catalog** - Find products by description/category  
3. **get_product_details** - Full product info
4. **get_product_availability** - Check merchants & stock
5. **get_best_deal** - Lowest price calculation
6. **add_to_cart** - Add items to cart
7. **get_cart_contents** - Review cart
8. **remove_from_cart** - Delete items
9. **clear_cart** - Empty cart
10. **apply_coupon** - Discount codes
11. **process_payment** - Checkout & order creation
12. **get_shopper_recommendations** - Personalized picks
13. **get_loyalty_info** - Rewards & tier status

---

## Conversation Flow

```
User: "Hi! I'm @priya_styles"
↓
Agent: [identify_shopper] → Shows greeting + loyalty info + offers recommendations
↓
User: "Show me red ethnic dresses"
↓
Agent: [search_catalog] → Lists matching products with prices
↓
User: "Tell me more about P003"
↓
Agent: [get_product_details + get_best_deal] → Full details + best merchant deal
↓
User: "Add to cart"
↓
Agent: [add_to_cart] → Confirms addition, shows cart total
↓
User: "Checkout"
↓
Agent: [get_cart_contents + process_payment] → Creates order, shows confirmation
```

---

## Why This Design?

1. **Zero Friction**: Chat interface minimizes clicks vs. traditional e-commerce
2. **Context Awareness**: Agent remembers cart, profile, preferences within conversation
3. **Smart Defaults**: Automatically selects best merchant/coupon without user asking
4. **Personalization**: Recommendations based on loyalty tier and category preference
5. **Scalability**: All logic lives in tools - easy to connect to real APIs
6. **Transparency**: Shows prices, offers, and reasoning conversationally

---

## Future Enhancements

- [ ] Image-based search (snap a photo, find similar products)
- [ ] Real-time inventory + supply chain tracking
- [ ] Live merchant integrations (Flipkart, Amazon APIs)
- [ ] Video product recommendations
- [ ] Group shopping (invite friends to co-curate cart)
- [ ] AR try-on for fashion items
- [ ] Payment gateway integration (Razorpay, Stripe)
- [ ] Multi-language support (Hindi, Tamil, Telugu, etc.)
- [ ] Seller verification & ratings
- [ ] Smart cart abandonment recovery
