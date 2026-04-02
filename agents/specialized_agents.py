"""
Specialized Agents for CurateAI Multi-Agent System

Includes:
1. IdentityAgent - Shopper identification
2. DiscoveryAgent - Product search and recommendations
3. PricingAgent - Price comparison
4. LoyaltyAgent - Rewards and tier management
5. CheckoutAgent - Cart and payment
"""

from typing import Dict, Optional, List, Any, Tuple
from agents.base_agent import BaseAgent, AgentResponse, AgentStatus
from core.llm_manager import LLMManager
from core.prompt_manager import PromptManager
from core.memory_manager import MemoryManager


class IdentityAgent(BaseAgent):
    """
    Identity Agent - Authenticates shoppers and provides personalization
    
    Responsibilities:
    - Shopper identification via @handle
    - Loyalty tier display
    - Personalized greetings
    - Profile information
    """

    AGENT_ID = "identity"
    AGENT_NAME = "Identity Agent"
    AGENT_DESCRIPTION = "Shopper authentication and personalization"
    DEFAULT_TOOLS = ["identify_shopper", "get_loyalty_info"]

    def _load_tools(self) -> List[Dict]:
        """Load identity tools"""
        return [
            {
                "name": "identify_shopper",
                "description": "Identify and authenticate a shopper by their @handle",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "social_handle": {
                            "type": "string",
                            "description": "The shopper's @handle (e.g., @priya_styles)"
                        }
                    },
                    "required": ["social_handle"]
                }
            },
            {
                "name": "get_loyalty_info",
                "description": "Get loyalty tier, points, and benefits for current shopper",
                "input_schema": {
                    "type": "object",
                    "properties": {}
                }
            }
        ]

    async def process(
        self,
        user_message: str,
        context: Optional[Dict] = None
    ) -> AgentResponse:
        """
        Process identity-related requests
        Handles shopper identification and authentication
        """
        try:
            # Check if message contains @handle
            handles = self._extract_handles(user_message)

            if handles:
                # Authenticate with handle
                shopper_info = self._identify_shopper(handles[0])
                if shopper_info:
                    # Update memory
                    self.memory_manager.update_shopping_context(
                        shopper_id=shopper_info["handle"],
                        loyalty_tier=shopper_info["loyalty_tier"],
                        reward_points=shopper_info["reward_points"]
                    )

                    # Format response
                    response_text = self._format_shopper_greeting(shopper_info)
                    return AgentResponse(
                        agent_id=self.agent_id,
                        agent_name=self.agent_name,
                        content=response_text,
                        status=AgentStatus.SUCCESS,
                        confidence=0.95
                    )
            
            # No handle provided, ask for it
            response_text = "Hi there! 👋 To personalize your experience, what's your @handle?\n\nOr pick from our shoppers: @priya_styles, @rohan_fits, @meera_looks, @dev_casual, @ananya_chic, @karan_style"
            
            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content=response_text,
                status=AgentStatus.SUCCESS,
                confidence=0.7
            )

        except Exception as e:
            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content="I couldn't identify you. Could you share your @handle?",
                status=AgentStatus.ERROR,
                error=str(e)
            )

    def _extract_handles(self, message: str) -> List[str]:
        """Extract @handles from message"""
        import re
        return re.findall(r'@\w+', message)

    def _identify_shopper(self, handle: str) -> Optional[Dict]:
        """Identify shopper from handle"""
        # Mock shopper database
        shoppers = {
            "@priya_styles": {
                "handle": "@priya_styles",
                "name": "Priya",
                "loyalty_tier": "Gold",
                "reward_points": 650,
                "preferences": {"style": "ethnic_elegant", "size": "M"}
            },
            "@rohan_fits": {
                "handle": "@rohan_fits",
                "name": "Rohan",
                "loyalty_tier": "Silver",
                "reward_points": 120,
                "preferences": {"style": "casual_sporty", "size": "L"}
            },
            "@meera_looks": {
                "handle": "@meera_looks",
                "name": "Meera",
                "loyalty_tier": "Platinum",
                "reward_points": 2500,
                "preferences": {"style": "western_chic", "size": "S"}
            },
            "@dev_casual": {
                "handle": "@dev_casual",
                "name": "Dev",
                "loyalty_tier": "Silver",
                "reward_points": 300,
                "preferences": {"style": "casual", "size": "M"}
            },
            "@ananya_chic": {
                "handle": "@ananya_chic",
                "name": "Ananya",
                "loyalty_tier": "Gold",
                "reward_points": 1200,
                "preferences": {"style": "fusion", "size": "XS"}
            },
            "@karan_style": {
                "handle": "@karan_style",
                "name": "Karan",
                "loyalty_tier": "Silver",
                "reward_points": 450,
                "preferences": {"style": "formal", "size": "XL"}
            }
        }

        handle_lower = handle.lower()
        for key, info in shoppers.items():
            if key.lower() == handle_lower:
                return info
        
        return None

    def _format_shopper_greeting(self, shopper_info: Dict) -> str:
        """Format personalized greeting"""
        tier = shopper_info["loyalty_tier"]
        tier_emoji = {"Silver": "⭐", "Gold": "✨", "Platinum": "👑"}[tier]
        name = shopper_info["name"]
        points = shopper_info["reward_points"]

        message = f"{tier_emoji} Hey {name}! Welcome back!\n\n"
        message += f"Loyalty Status:\n"
        message += f"• Tier: {tier} {tier_emoji}\n"
        message += f"• Points: {points}\n"
        
        if tier == "Gold":
            message += f"• Benefit: Earn 2x points on every purchase 🎁\n"
        elif tier == "Platinum":
            message += f"• Benefit: Earn 3x points + exclusive VIP deals 👑\n"

        message += f"\nHow can I help you shop today? 🛍️"
        return message


class DiscoveryAgent(BaseAgent):
    """
    Discovery Agent - Product search, recommendations, image analysis
    
    Responsibilities:
    - Catalog search
    - Personalized recommendations
    - Image analysis via vision model
    - OCR text extraction
    - Product details retrieval
    """

    AGENT_ID = "discovery"
    AGENT_NAME = "Discovery Agent"
    AGENT_DESCRIPTION = "Product search and visual analysis"
    DEFAULT_TOOLS = [
        "search_catalog",
        "get_product_details",
        "get_shopper_recommendations",
        "process_image",
        "extract_ocr_text"
    ]

    def _load_tools(self) -> List[Dict]:
        """Load discovery tools"""
        return [
            {
                "name": "search_catalog",
                "description": "Search product catalog by keywords (style, color, category)",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query (e.g., 'red ethnic dresses')"
                        },
                        "category": {
                            "type": "string",
                            "description": "Optional: specific category to search in",
                            "enum": ["ethnic", "western", "footwear", "accessories", "casual"]
                        },
                        "limit": {
                            "type": "integer",
                            "description": "Maximum results to return (default: 5)",
                            "default": 5
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "get_product_details",
                "description": "Get detailed information about a specific product",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "string",
                            "description": "Product ID to get details for"
                        }
                    },
                    "required": ["product_id"]
                }
            },
            {
                "name": "get_shopper_recommendations",
                "description": "Get personalized recommendations based on shopper's history",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "shopper_id": {
                            "type": "string",
                            "description": "Shopper's ID"
                        }
                    },
                    "required": ["shopper_id"]
                }
            },
            {
                "name": "process_image",
                "description": "Analyze uploaded image for product features (color, style, pattern)",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "image_path": {
                            "type": "string",
                            "description": "Path to image file"
                        }
                    },
                    "required": ["image_path"]
                }
            },
            {
                "name": "extract_ocr_text",
                "description": "Extract text from image (brand, price, labels)",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "image_path": {
                            "type": "string",
                            "description": "Path to image file"
                        }
                    },
                    "required": ["image_path"]
                }
            }
        ]

    async def process(
        self,
        user_message: str,
        context: Optional[Dict] = None
    ) -> AgentResponse:
        """
        Process discovery requests
        Handles: search, recommendations, image analysis
        """
        try:
            # Check if image is mentioned
            if "image" in user_message.lower() or "upload" in user_message.lower():
                # Image analysis flow
                response_text = "📸 Great! I can help analyze a product image.\n\nWhat product are you interested in, and what would you like to know?"
            else:
                # Search/recommendation flow
                response_text = "🔍 Let me search for products matching your style...\n\nSome popular searches: red ethnic dresses, blue jeans, summer footwear, statement accessories"

            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content=response_text,
                status=AgentStatus.SUCCESS,
                confidence=0.8
            )

        except Exception as e:
            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content="I couldn't search for products. Could you describe what you're looking for?",
                status=AgentStatus.ERROR,
                error=str(e)
            )


class PricingAgent(BaseAgent):
    """
    Pricing Agent - Price comparison and deal optimization
    
    Responsibilities:
    - Compare prices across merchants
    - Calculate discounts
    - Show coupon opportunities
    - Highlight best deals
    """

    AGENT_ID = "pricing"
    AGENT_NAME = "Pricing Agent"
    AGENT_DESCRIPTION = "Price comparison and deal optimization"
    DEFAULT_TOOLS = [
        "get_product_availability",
        "get_best_deal",
        "apply_coupon"
    ]

    def _load_tools(self) -> List[Dict]:
        """Load pricing tools"""
        return [
            {
                "name": "get_product_availability",
                "description": "Get product availability and price from different merchants",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "string",
                            "description": "Product ID to check availability"
                        }
                    },
                    "required": ["product_id"]
                }
            },
            {
                "name": "get_best_deal",
                "description": "Find the best price for a product including all discounts",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "string",
                            "description": "Product ID"
                        }
                    },
                    "required": ["product_id"]
                }
            },
            {
                "name": "apply_coupon",
                "description": "Apply a coupon code to get additional discounts",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "coupon_code": {
                            "type": "string",
                            "description": "Coupon code to apply"
                        },
                        "product_id": {
                            "type": "string",
                            "description": "Product to apply coupon to"
                        }
                    },
                    "required": ["coupon_code", "product_id"]
                }
            }
        ]

    async def process(
        self,
        user_message: str,
        context: Optional[Dict] = None
    ) -> AgentResponse:
        """
        Process pricing requests
        Handles: price comparison, deals, coupons
        """
        try:
            response_text = "💰 I can help you find the best deals!\n\nI can:\n• Compare prices across merchants\n• Show available coupons\n• Calculate total savings\n• Apply discount codes\n\nWhat would you like to know?"

            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content=response_text,
                status=AgentStatus.SUCCESS,
                confidence=0.8
            )

        except Exception as e:
            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content="I couldn't get pricing information. Please try again.",
                status=AgentStatus.ERROR,
                error=str(e)
            )


class LoyaltyAgent(BaseAgent):
    """
    Loyalty Agent - Rewards and tier management
    
    Responsibilities:
    - Show loyalty tier and benefits
    - Calculate rewards
    - Motivate tier progression
    - Track points history
    """

    AGENT_ID = "loyalty"
    AGENT_NAME = "Loyalty Agent"
    AGENT_DESCRIPTION = "Rewards and loyalty tier management"
    DEFAULT_TOOLS = []

    def _load_tools(self) -> List[Dict]:
        """Load loyalty tools"""
        return []

    async def process(
        self,
        user_message: str,
        context: Optional[Dict] = None
    ) -> AgentResponse:
        """
        Process loyalty requests
        Handles: tier info, rewards, benefits
        """
        try:
            ctx = self.memory_manager.shopping_context
            
            message = f"🎁 Loyalty Program Information\n\n"
            message += f"Your Tier: {ctx.loyalty_tier}\n"
            message += f"Current Points: {ctx.reward_points}\n"
            
            if ctx.loyalty_tier == "Silver":
                message += f"\n💡 Earn 1x points on each purchase\n"
                message += f"• Progress to Gold: Need 500 points (397 more to go!)\n"
            elif ctx.loyalty_tier == "Gold":
                message += f"\n✨ Earn 2x points on each purchase\n"
                message += f"• Progress to Platinum: Need 2000 points ({2000 - ctx.reward_points} more to go!)\n"
            elif ctx.loyalty_tier == "Platinum":
                message += f"\n👑 Earn 3x points on each purchase\n"
                message += f"• Exclusive VIP deals available\n"
            
            message += f"\nContinue shopping to earn rewards! 🛍️"

            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content=message,
                status=AgentStatus.SUCCESS,
                confidence=0.9
            )

        except Exception as e:
            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content="I couldn't retrieve loyalty information.",
                status=AgentStatus.ERROR,
                error=str(e)
            )


class CheckoutAgent(BaseAgent):
    """
    Checkout Agent - Cart management and payment
    
    Responsibilities:
    - Manage shopping cart
    - Calculate totals
    - Process payments
    - Generate confirmations
    """

    AGENT_ID = "checkout"
    AGENT_NAME = "Checkout Agent"
    AGENT_DESCRIPTION = "Cart management and payment processing"
    DEFAULT_TOOLS = [
        "add_to_cart",
        "get_cart_contents",
        "remove_from_cart",
        "clear_cart",
        "apply_coupon",
        "process_payment"
    ]

    def _load_tools(self) -> List[Dict]:
        """Load checkout tools"""
        return [
            {
                "name": "add_to_cart",
                "description": "Add a product to shopping cart",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "product_id": {"type": "string", "description": "Product ID"},
                        "quantity": {"type": "integer", "description": "Quantity (default: 1)"}
                    },
                    "required": ["product_id"]
                }
            },
            {
                "name": "get_cart_contents",
                "description": "Get current shopping cart contents and total",
                "input_schema": {"type": "object", "properties": {}}
            },
            {
                "name": "remove_from_cart",
                "description": "Remove a product from cart",
                "input_schema": {
                    "type": "object",
                    "properties": {"product_id": {"type": "string", "description": "Product ID to remove"}},
                    "required": ["product_id"]
                }
            },
            {
                "name": "process_payment",
                "description": "Process payment and complete order",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "payment_method": {
                            "type": "string",
                            "description": "Payment method",
                            "enum": ["card", "upi", "wallet", "cod"]
                        }
                    },
                    "required": ["payment_method"]
                }
            }
        ]

    async def process(
        self,
        user_message: str,
        context: Optional[Dict] = None
    ) -> AgentResponse:
        """
        Process checkout requests
        Handles: cart, payment, orders
        """
        try:
            ctx = self.memory_manager.shopping_context
            
            if len(ctx.cart_items) == 0:
                response_text = "🛒 Your cart is empty! Let me help you find something great to shop for."
            else:
                response_text = f"🛒 Your Cart ({len(ctx.cart_items)} items)\n\n"
                for item in ctx.cart_items:
                    total = item["price"] * item["quantity"]
                    response_text += f"• {item['product_name']}: ₹{item['price']} x {item['quantity']} = ₹{total}\n"
                
                response_text += f"\nTotal: ₹{ctx.current_total}\n\n"
                response_text += "Ready to checkout? I can help with payment! 💳"

            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content=response_text,
                status=AgentStatus.SUCCESS,
                confidence=0.9
            )

        except Exception as e:
            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content="I couldn't access your cart.",
                status=AgentStatus.ERROR,
                error=str(e)
            )
