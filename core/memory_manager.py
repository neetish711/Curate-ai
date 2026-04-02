"""
Memory Manager - Conversation history and context management
Maintains full conversation history and structured context
"""

import json
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from enum import Enum


class AgentType(Enum):
    """Agent types"""
    ROUTER = "router"
    IDENTITY = "identity"
    DISCOVERY = "discovery"
    PRICING = "pricing"
    LOYALTY = "loyalty"
    CHECKOUT = "checkout"


@dataclass
class Message:
    """Single message in conversation"""
    role: str  # "user", "assistant"
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    agent: Optional[AgentType] = None
    tool_calls: List[Dict] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "agent": self.agent.value if self.agent else None,
            "tool_calls": self.tool_calls,
            "metadata": self.metadata
        }


@dataclass
class ShoppingContext:
    """User's shopping context"""
    shopper_id: Optional[str] = None
    loyalty_tier: str = "Silver"
    reward_points: int = 0
    cart_items: List[Dict] = field(default_factory=list)
    viewed_products: List[str] = field(default_factory=list)
    preferences: Dict[str, Any] = field(default_factory=dict)
    current_total: float = 0.0

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)

    def from_dict(self, data: Dict):
        """Update from dictionary"""
        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)


@dataclass
class RoutingTrace:
    """Record of agent routing decision"""
    user_message: str
    router_intent: str
    router_confidence: float
    selected_agent: str
    reasoning: str
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "user_message": self.user_message,
            "router_intent": self.router_intent,
            "router_confidence": self.router_confidence,
            "selected_agent": self.selected_agent,
            "reasoning": self.reasoning,
            "timestamp": self.timestamp.isoformat()
        }


class MemoryManager:
    """
    Centralized conversation memory and context management
    
    Features:
    - Full conversation history
    - Structured shopping context
    - Agent routing traces
    - Session persistence
    """

    def __init__(self):
        """Initialize memory manager"""
        self.conversation_history: List[Message] = []
        self.shopping_context = ShoppingContext()
        self.routing_traces: List[RoutingTrace] = []
        self.session_start = datetime.now()

    def add_message(
        self,
        role: str,
        content: str,
        agent: Optional[AgentType] = None,
        tool_calls: Optional[List[Dict]] = None,
        metadata: Optional[Dict] = None
    ) -> Message:
        """Add message to conversation history"""
        message = Message(
            role=role,
            content=content,
            agent=agent,
            tool_calls=tool_calls or [],
            metadata=metadata or {}
        )
        self.conversation_history.append(message)
        return message

    def get_conversation_history(self, limit: Optional[int] = None) -> List[Dict]:
        """Get conversation history as list of dicts"""
        history = self.conversation_history
        if limit:
            history = history[-limit:]
        return [msg.to_dict() for msg in history]

    def get_recent_context(self, num_messages: int = 5) -> str:
        """Get recent context as formatted string"""
        recent = self.conversation_history[-num_messages:]
        context = "Recent conversation:\n"
        for msg in recent:
            role = "User" if msg.role == "user" else msg.agent.value.title() if msg.agent else "Assistant"
            context += f"{role}: {msg.content}\n"
        return context

    def update_shopping_context(self, **kwargs):
        """Update shopping context"""
        for key, value in kwargs.items():
            if hasattr(self.shopping_context, key):
                setattr(self.shopping_context, key, value)

    def get_shopping_context_summary(self) -> str:
        """Get shopping context as formatted summary"""
        ctx = self.shopping_context
        summary = f"""
Current Shopping Context:
- Shopper ID: {ctx.shopper_id or 'Unknown'}
- Loyalty Tier: {ctx.loyalty_tier}
- Reward Points: {ctx.reward_points}
- Cart Items: {len(ctx.cart_items)} items
- Total: ₹{ctx.current_total:.2f}
- Recently Viewed: {', '.join(ctx.viewed_products[-3:]) if ctx.viewed_products else 'None'}
"""
        return summary

    def add_cart_item(self, product_id: str, product_name: str, price: float, quantity: int = 1):
        """Add item to cart"""
        ctx = self.shopping_context
        
        # Check if already in cart
        for item in ctx.cart_items:
            if item["product_id"] == product_id:
                item["quantity"] += quantity
                self._recalculate_total()
                return
        
        # Add new item
        ctx.cart_items.append({
            "product_id": product_id,
            "product_name": product_name,
            "price": price,
            "quantity": quantity
        })
        self._recalculate_total()

    def remove_cart_item(self, product_id: str) -> bool:
        """Remove item from cart"""
        ctx = self.shopping_context
        original_length = len(ctx.cart_items)
        ctx.cart_items = [item for item in ctx.cart_items if item["product_id"] != product_id]
        
        if len(ctx.cart_items) < original_length:
            self._recalculate_total()
            return True
        return False

    def clear_cart(self):
        """Clear shopping cart"""
        self.shopping_context.cart_items = []
        self.shopping_context.current_total = 0.0

    def add_viewed_product(self, product_id: str):
        """Add product to viewed history"""
        ctx = self.shopping_context
        if product_id not in ctx.viewed_products:
            ctx.viewed_products.append(product_id)
        # Keep only last 10
        ctx.viewed_products = ctx.viewed_products[-10:]

    def record_routing_decision(
        self,
        user_message: str,
        router_intent: str,
        router_confidence: float,
        selected_agent: str,
        reasoning: str
    ) -> RoutingTrace:
        """Record a routing decision"""
        trace = RoutingTrace(
            user_message=user_message,
            router_intent=router_intent,
            router_confidence=router_confidence,
            selected_agent=selected_agent,
            reasoning=reasoning
        )
        self.routing_traces.append(trace)
        return trace

    def get_routing_history(self, limit: Optional[int] = None) -> List[Dict]:
        """Get routing traces"""
        traces = self.routing_traces
        if limit:
            traces = traces[-limit:]
        return [trace.to_dict() for trace in traces]

    def get_agent_usage_stats(self) -> Dict[str, int]:
        """Get count of times each agent was used"""
        stats = {}
        for trace in self.routing_traces:
            agent = trace.selected_agent
            stats[agent] = stats.get(agent, 0) + 1
        return stats

    def get_session_summary(self) -> Dict[str, Any]:
        """Get summary of current session"""
        return {
            "session_start": self.session_start.isoformat(),
            "session_duration": (datetime.now() - self.session_start).total_seconds(),
            "total_messages": len(self.conversation_history),
            "total_routing_decisions": len(self.routing_traces),
            "agent_usage": self.get_agent_usage_stats(),
            "shopping_context": self.shopping_context.to_dict(),
            "cart_value": self.shopping_context.current_total,
            "cart_items_count": len(self.shopping_context.cart_items)
        }

    def export_session(self, filepath: str) -> bool:
        """Export entire session to file"""
        try:
            session_data = {
                "session_summary": self.get_session_summary(),
                "conversation_history": self.get_conversation_history(),
                "routing_traces": self.get_routing_history(),
                "final_context": self.shopping_context.to_dict()
            }
            with open(filepath, 'w') as f:
                json.dump(session_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Error exporting session: {e}")
            return False

    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        self.routing_traces = []
        self.clear_cart()

    def _recalculate_total(self):
        """Recalculate cart total"""
        ctx = self.shopping_context
        total = 0.0
        for item in ctx.cart_items:
            total += item["price"] * item["quantity"]
        ctx.current_total = total


# Global memory instance (per session)
_memory_manager = None


def get_memory_manager() -> MemoryManager:
    """Get or create memory manager singleton"""
    global _memory_manager
    if _memory_manager is None:
        _memory_manager = MemoryManager()
    return _memory_manager


def reset_memory():
    """Reset memory (e.g., for new session)"""
    global _memory_manager
    _memory_manager = None
