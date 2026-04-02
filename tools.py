import json
import pandas as pd
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA = Path(__file__).parent / "data"

# In-memory cart storage (per session)
CARTS: Dict[str, List[Dict[str, Any]]] = {}


def identify_shopper(social_handle: str) -> dict:
    """Identify shopper by social handle."""
    shoppers = json.loads((DATA / "shoppers.json").read_text())
    handle = social_handle.lower().lstrip("@")
    match = next((s for s in shoppers if s["social_handle"].lower() == handle), None)
    
    if match:
        return {"found": True, "shopper": match}
    return {"found": False, "message": "Handle not found. Sending OTP for verification.", "otp_sent": True}


def search_catalog(style_description: str, top_category: str = None) -> dict:
    """Search catalog by style description and optional category."""
    df = pd.read_csv(DATA / "catalog.csv")
    
    # Filter by category if provided
    if top_category:
        df = df[df["category"].str.lower() == top_category.lower()]
    
    # Search description and tags
    search_lower = style_description.lower()
    mask = (
        df["name"].str.lower().str.contains(search_lower, na=False) |
        df["description"].str.lower().str.contains(search_lower, na=False) |
        df["tags"].str.lower().str.contains(search_lower, na=False)
    )
    
    results = df[mask].to_dict("records")
    
    return {
        "query": style_description,
        "category_filter": top_category,
        "count": len(results),
        "products": results[:10]  # Top 10 results
    }


def get_product_details(product_id: str) -> dict:
    """Get detailed information about a product."""
    df = pd.read_csv(DATA / "catalog.csv")
    product = df[df["product_id"] == product_id.upper()]
    
    if product.empty:
        return {"error": "Product not found", "product_id": product_id}
    
    product_data = product.iloc[0].to_dict()
    
    return {
        "found": True,
        "product": product_data,
        "product_id": product_id.upper()
    }


def get_product_availability(product_id: str) -> dict:
    """Get availability and pricing across merchants."""
    prices = json.loads((DATA / "prices.json").read_text())
    pid = product_id.upper()
    
    if pid not in prices:
        return {"error": "Product not found in pricing data", "product_id": pid}
    
    merchant_prices = prices[pid]
    
    # Calculate best deal
    best_deal = None
    best_price = float("inf")
    
    for merchant, details in merchant_prices.items():
        final_price = details["price"] - details.get("coupon_discount", 0)
        if final_price < best_price:
            best_price = final_price
            best_deal = {
                "merchant": merchant,
                "price": details["price"],
                "coupon": details["coupon"],
                "coupon_discount": details.get("coupon_discount", 0),
                "cashback": details.get("cashback", 0),
                "final_price": final_price
            }
    
    return {
        "product_id": pid,
        "merchants": merchant_prices,
        "best_deal": best_deal,
        "merchant_count": len(merchant_prices)
    }


def get_best_deal(product_id: str) -> dict:
    """Get the best deal for a product across all merchants."""
    availability = get_product_availability(product_id)
    
    if "error" in availability:
        return availability
    
    return {
        "product_id": product_id.upper(),
        "best_deal": availability["best_deal"]
    }


def add_to_cart(social_handle: str, product_id: str, quantity: int = 1, merchant: str = None) -> dict:
    """Add product to cart."""
    shopper = identify_shopper(social_handle)
    if not shopper["found"]:
        return {"error": "Shopper not found"}
    
    product = get_product_details(product_id)
    if "error" in product:
        return product
    
    # If no merchant specified, get best deal
    if not merchant:
        best_deal = get_best_deal(product_id)
        if "best_deal" in best_deal:
            merchant = best_deal["best_deal"]["merchant"]
        else:
            merchant = "merchant_a"
    
    # Initialize cart for shopper if needed
    if social_handle not in CARTS:
        CARTS[social_handle] = []
    
    # Add to cart
    item = {
        "product_id": product_id.upper(),
        "name": product["product"]["name"],
        "quantity": quantity,
        "merchant": merchant,
        "unit_price": product["product"]["price"]
    }
    
    CARTS[social_handle].append(item)
    
    return {
        "success": True,
        "message": f"Added {quantity}x {product['product']['name']} to cart",
        "cart_size": len(CARTS[social_handle])
    }


def get_cart_contents(social_handle: str) -> dict:
    """Get current cart contents."""
    if social_handle not in CARTS:
        return {"cart": [], "total": 0, "item_count": 0}
    
    cart = CARTS[social_handle]
    total = sum(item["quantity"] * item["unit_price"] for item in cart)
    
    return {
        "social_handle": social_handle,
        "cart": cart,
        "item_count": len(cart),
        "total_items": sum(item["quantity"] for item in cart),
        "total": total
    }


def apply_coupon(social_handle: str, coupon_code: str) -> dict:
    """Apply coupon to cart."""
    prices = json.loads((DATA / "prices.json").read_text())
    
    cart_data = get_cart_contents(social_handle)
    if not cart_data["cart"]:
        return {"error": "Cart is empty"}
    
    total_discount = 0
    applied = []
    
    # Check coupon against products
    for item in cart_data["cart"]:
        pid = item["product_id"]
        merchant = item["merchant"]
        
        if pid in prices and merchant in prices[pid]:
            merchant_data = prices[pid][merchant]
            if merchant_data.get("coupon") == coupon_code:
                discount = merchant_data.get("coupon_discount", 0) * item["quantity"]
                total_discount += discount
                applied.append({
                    "product_id": pid,
                    "discount": discount
                })
    
    if not applied:
        return {"error": f"Coupon {coupon_code} not applicable to cart items"}
    
    original_total = cart_data["total"]
    new_total = original_total - total_discount
    
    return {
        "coupon": coupon_code,
        "applied_items": applied,
        "discount": total_discount,
        "original_total": original_total,
        "new_total": new_total,
        "savings": total_discount
    }


def process_payment(social_handle: str, amount: float) -> dict:
    """Process payment for order."""
    shopper = identify_shopper(social_handle)
    if not shopper["found"]:
        return {"error": "Shopper not found"}
    
    cart_data = get_cart_contents(social_handle)
    if not cart_data["cart"]:
        return {"error": "Cart is empty"}
    
    # Simulate payment processing
    order_id = f"ORD-{social_handle[:3].upper()}-{len(cart_data['cart']) * 100}"
    
    result = {
        "success": True,
        "order_id": order_id,
        "shopper": shopper["shopper"]["name"],
        "social_handle": social_handle,
        "order_items": len(cart_data["cart"]),
        "total_items": cart_data["total_items"],
        "amount": amount,
        "payment_status": "confirmed",
        "delivery_estimate": "3-5 business days",
        "message": f"Order {order_id} confirmed! Delivery in 3-5 days."
    }
    
    # Clear cart after successful payment
    if social_handle in CARTS:
        CARTS[social_handle] = []
    
    return result


def get_shopper_recommendations(social_handle: str) -> dict:
    """Get personalized recommendations based on shopper profile."""
    shopper = identify_shopper(social_handle)
    if not shopper["found"]:
        return {"error": "Shopper not found"}
    
    shopper_data = shopper["shopper"]
    top_category = shopper_data.get("top_category", "casual wear")
    
    # Get products from top category
    df = pd.read_csv(DATA / "catalog.csv")
    recommended = df[df["category"].str.lower() == top_category.lower()]
    
    recommendations = {
        "social_handle": social_handle,
        "shopper_name": shopper_data["name"],
        "loyalty_tier": shopper_data["loyalty_tier"],
        "preferred_category": top_category,
        "reward_balance": shopper_data["reward_balance"],
        "recommendations": recommended.sample(min(5, len(recommended))).to_dict("records"),
        "message": f"Hi {shopper_data['name']}! Here are personalized picks from {top_category}."
    }
    
    return recommendations


def get_loyalty_info(social_handle: str) -> dict:
    """Get shopper's loyalty program status."""
    shopper = identify_shopper(social_handle)
    if not shopper["found"]:
        return {"error": "Shopper not found"}
    
    data = shopper["shopper"]
    
    # Calculate tier progression
    tier_thresholds = {"Silver": 0, "Gold": 500, "Platinum": 2000}
    current_threshold = tier_thresholds.get(data["loyalty_tier"], 0)
    next_tier = "Platinum" if data["loyalty_tier"] == "Gold" else ("Gold" if data["loyalty_tier"] == "Silver" else "Platinum")
    next_threshold = tier_thresholds.get(next_tier, 2000)
    
    return {
        "social_handle": social_handle,
        "name": data["name"],
        "loyalty_tier": data["loyalty_tier"],
        "reward_balance": data["reward_balance"],
        "days_since_last_order": data["last_order_days"],
        "rto_count": data["rto_count"],
        "next_tier": next_tier,
        "points_to_next_tier": max(0, next_threshold - data["reward_balance"])
    }


def clear_cart(social_handle: str) -> dict:
    """Clear the shopping cart."""
    if social_handle in CARTS:
        CARTS[social_handle] = []
        return {"success": True, "message": "Cart cleared"}
    return {"success": True, "message": "Cart was already empty"}


def remove_from_cart(social_handle: str, product_id: str) -> dict:
    """Remove a product from cart."""
    if social_handle not in CARTS:
        return {"error": "Cart is empty"}
    
    pid = product_id.upper()
    initial_count = len(CARTS[social_handle])
    CARTS[social_handle] = [item for item in CARTS[social_handle] if item["product_id"] != pid]
    
    if len(CARTS[social_handle]) < initial_count:
        return {"success": True, "message": f"Removed {pid} from cart"}
    
    return {"error": f"Product {pid} not found in cart"}
