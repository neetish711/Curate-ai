"""
Router Agent - Intelligent intent detection and agent routing
Analyzes user messages and directs them to the most appropriate specialized agent
"""

import json
from typing import Dict, Optional, List
import re

from agents.base_agent import BaseAgent, AgentResponse, AgentStatus
from core.llm_manager import LLMManager
from core.prompt_manager import PromptManager
from core.memory_manager import MemoryManager


class RouterAgent(BaseAgent):
    """
    Router Agent - Detects user intent and routes to appropriate agent
    
    Intent types:
    - IDENTITY: Shopper identification, authentication, profile
    - DISCOVERY: Product search, recommendations, image analysis
    - PRICING: Price comparison, deals, coupons
    - LOYALTY: Rewards, tier, benefits
    - CHECKOUT: Cart, payment, orders
    """

    AGENT_ID = "router"
    AGENT_NAME = "Router Agent"
    AGENT_DESCRIPTION = "Intelligent intent detection and routing"

    # Intent keywords and weights for fallback keyword matching
    INTENT_KEYWORDS = {
        "identity": {
            "keywords": ["who am i", "identify", "login", "authenticate", "profile", "@", "my handle"],
            "weight": 1.0
        },
        "discovery": {
            "keywords": ["show", "search", "find", "look for", "recommend", "suggest", "image", "brand", "style"],
            "weight": 1.0
        },
        "pricing": {
            "keywords": ["price", "cost", "deal", "coupon", "discount", "cheap", "expensive", "save", "rupee"],
            "weight": 0.8
        },
        "loyalty": {
            "keywords": ["reward", "points", "tier", "loyalty", "benefit", "member", "gold", "platinum"],
            "weight": 0.8
        },
        "checkout": {
            "keywords": ["cart", "buy", "purchase", "checkout", "pay", "order", "add to cart"],
            "weight": 1.0
        }
    }

    def __init__(
        self,
        llm_manager: LLMManager,
        prompt_manager: PromptManager,
        memory_manager: MemoryManager
    ):
        """Initialize Router Agent"""
        super().__init__(
            llm_manager=llm_manager,
            prompt_manager=prompt_manager,
            memory_manager=memory_manager,
            agent_id="router"
        )

    def _load_tools(self) -> List[Dict]:
        """Router doesn't use tools"""
        return []

    async def route(self, user_message: str) -> Dict:
        """
        Detect intent and route to agent
        
        Returns:
        {
            "primary_intent": "checkpoint|discovery|pricing|loyalty|checkout",
            "confidence": 0.0-1.0,
            "reasoning": "explanation",
            "selected_agent": "target_agent_id"
        }
        """
        try:
            # Try LLM-based routing first
            routing = await self._route_with_llm(user_message)
            if routing and routing.get("confidence", 0) > 0.5:
                return routing
        except Exception as e:
            print(f"LLM routing failed: {e}, falling back to keyword matching")

        # Fallback: keyword-based routing
        routing = self._route_with_keywords(user_message)
        return routing

    async def _route_with_llm(self, user_message: str) -> Optional[Dict]:
        """Route using LLM analysis"""
        try:
            # Prepare prompt for routing
            prompt_content = f"""Analyze this user message and detect their intent.

User message: "{user_message}"

Detect the PRIMARY intent (the one most likely):
- IDENTITY: Asking who they are, login, profile, @handle
- DISCOVERY: Looking for products, search, recommendations, images
- PRICING: Asking about prices, deals, coupons, discounts
- LOYALTY: Asking about rewards, points, tier, benefits
- CHECKOUT: Adding to cart, buying, payment, checkout

Response with ONLY this JSON (no extra text):
{{
    "primary_intent": "IDENTITY|DISCOVERY|PRICING|LOYALTY|CHECKOUT",
    "confidence": 0.0-1.0,
    "reasoning": "one sentence explanation"
}}"""

            # In a real implementation, this would call the LLM
            # For now using keyword matching with LLM simulation
            result = self._parse_intent_with_llm(user_message)
            return result

        except Exception as e:
            print(f"LLM routing error: {e}")
            return None

    def _parse_intent_with_llm(self, user_message: str) -> Dict:
        """
        Simulate LLM intent parsing
        In production, would call actual LLM
        """
        # Keyword-based scoring
        scores = {}
        message_lower = user_message.lower()

        for intent, info in self.INTENT_KEYWORDS.items():
            score = 0.0
            matches = 0
            for keyword in info["keywords"]:
                if keyword in message_lower:
                    score += 1
                    matches += 1
            
            if matches > 0:
                scores[intent] = (score / len(info["keywords"])) * info["weight"]

        if not scores:
            # Default to discovery
            return {
                "primary_intent": "DISCOVERY",
                "confidence": 0.3,
                "reasoning": "No clear intent detected, defaulting to discovery",
                "selected_agent": "discovery"
            }

        # Get intent with highest score
        best_intent = max(scores, key=scores.get)
        confidence = min(scores[best_intent], 0.95)  # Cap at 0.95

        return {
            "primary_intent": best_intent.upper(),
            "confidence": confidence,
            "reasoning": f"Detected {best_intent} intent from message keywords",
            "selected_agent": best_intent
        }

    def _route_with_keywords(self, user_message: str) -> Dict:
        """
        Fallback routing using keyword matching
        Used when LLM routing fails or confidence is low
        """
        message_lower = user_message.lower()
        scores = {}

        # Score each intent
        for intent, info in self.INTENT_KEYWORDS.items():
            score = 0
            for keyword in info["keywords"]:
                if keyword in message_lower:
                    score += info["weight"]
            
            if score > 0:
                scores[intent] = score

        if not scores:
            # No keywords matched, default to discovery
            return {
                "primary_intent": "DISCOVERY",
                "confidence": 0.2,
                "reasoning": "No keywords matched, defaulting to discovery",
                "selected_agent": "discovery"
            }

        # Get highest scoring intent
        best_intent = max(scores, key=scores.get)
        # Confidence based on score magnitude
        confidence = min(scores[best_intent] / 3.0, 0.85)

        return {
            "primary_intent": best_intent.upper(),
            "confidence": confidence,
            "reasoning": f"Keyword matching detected {best_intent} intent",
            "selected_agent": best_intent
        }

    def get_routing_stats(self) -> Dict:
        """Get routing statistics"""
        traces = self.memory_manager.get_routing_history()
        
        agent_counts = {}
        intent_distribution = {}
        avg_confidence = 0.0

        if traces:
            for trace in traces:
                agent = trace["selected_agent"]
                agent_counts[agent] = agent_counts.get(agent, 0) + 1
                
                intent = trace["router_intent"]
                intent_distribution[intent] = intent_distribution.get(intent, 0) + 1
                
                avg_confidence += trace["router_confidence"]

            avg_confidence /= len(traces)

        return {
            "total_routing_decisions": len(traces),
            "agents_used": agent_counts,
            "intents_detected": intent_distribution,
            "average_confidence": avg_confidence
        }

    def get_agent_for_intent(self, intent: str) -> Optional[str]:
        """
        Get agent ID for intent
        Maps intent names to agent IDs
        """
        intent_to_agent = {
            "IDENTITY": "identity",
            "DISCOVERY": "discovery",
            "PRICING": "pricing",
            "LOYALTY": "loyalty",
            "CHECKOUT": "checkout"
        }
        return intent_to_agent.get(intent.upper())

    async def process(
        self,
        user_message: str,
        context: Optional[Dict] = None
    ) -> AgentResponse:
        """
        Process user message and return routing decision
        
        Returns AgentResponse with routing details in metadata
        """
        try:
            # Get routing decision
            routing = await self.route(user_message)

            # Get target agent
            target_agent = self.get_agent_for_intent(routing["primary_intent"])

            # Record routing in memory
            self.memory_manager.record_routing_decision(
                user_message=user_message,
                router_intent=routing["primary_intent"],
                router_confidence=routing["confidence"],
                selected_agent=target_agent,
                reasoning=routing["reasoning"]
            )

            # Return routing response (not shown to user)
            return AgentResponse(
                agent_id="router",
                agent_name="Router",
                content=routing["reasoning"],
                status=AgentStatus.SUCCESS,
                confidence=routing["confidence"],
                metadata={
                    "intent": routing["primary_intent"],
                    "target_agent": target_agent,
                    "reasoning": routing["reasoning"]
                }
            )

        except Exception as e:
            return AgentResponse(
                agent_id="router",
                agent_name="Router",
                content="Error in routing",
                status=AgentStatus.ERROR,
                error=str(e)
            )
