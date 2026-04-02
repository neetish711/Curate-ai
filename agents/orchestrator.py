"""
Agent Orchestrator - Coordinates multi-agent workflow
Manages router, agent selection, tool calling, and response formatting
"""

from typing import Dict, Optional, List, Any
import asyncio

from agents.router_agent import RouterAgent
from agents.specialized_agents import (
    IdentityAgent,
    DiscoveryAgent,
    PricingAgent,
    LoyaltyAgent,
    CheckoutAgent
)
from agents.base_agent import BaseAgent, AgentResponse, AgentStatus
from core.llm_manager import LLMManager, get_llm_manager
from core.prompt_manager import PromptManager, get_prompt_manager
from core.memory_manager import MemoryManager, get_memory_manager


class AgentOrchestrator:
    """
    Master orchestrator for multi-agent system
    
    Workflow:
    1. User message → Router (intent detection)
    2. Router → Select specialized agent
    3. Specialized agent → Process with tools
    4. Format response → Return to user
    5. Update memory → Record interaction
    """

    def __init__(
        self,
        llm_manager: Optional[LLMManager] = None,
        prompt_manager: Optional[PromptManager] = None,
        memory_manager: Optional[MemoryManager] = None
    ):
        """Initialize orchestrator with managers"""
        self.llm_manager = llm_manager or get_llm_manager()
        self.prompt_manager = prompt_manager or get_prompt_manager()
        self.memory_manager = memory_manager or get_memory_manager()

        # Initialize all agents
        self._init_agents()

    def _init_agents(self):
        """Initialize all agents"""
        self.router = RouterAgent(
            self.llm_manager,
            self.prompt_manager,
            self.memory_manager
        )

        self.agents = {
            "identity": IdentityAgent(
                self.llm_manager,
                self.prompt_manager,
                self.memory_manager
            ),
            "discovery": DiscoveryAgent(
                self.llm_manager,
                self.prompt_manager,
                self.memory_manager
            ),
            "pricing": PricingAgent(
                self.llm_manager,
                self.prompt_manager,
                self.memory_manager
            ),
            "loyalty": LoyaltyAgent(
                self.llm_manager,
                self.prompt_manager,
                self.memory_manager
            ),
            "checkout": CheckoutAgent(
                self.llm_manager,
                self.prompt_manager,
                self.memory_manager
            )
        }

    async def process_user_input(
        self,
        user_message: str,
        image_path: Optional[str] = None,
        debug_mode: bool = False
    ) -> Dict[str, Any]:
        """
        Main processing pipeline
        
        Args:
            user_message: User's text input
            image_path: Optional image path for vision analysis
            debug_mode: Include routing details in response
        
        Returns:
            {
                "response": "User-facing response",
                "agent": "Which agent handled it",
                "confidence": 0.0-1.0,
                "routing": {...},  # Only if debug_mode=True
                "metadata": {...}
            }
        """
        try:
            # 1. Add to memory
            self.memory_manager.add_message(
                role="user",
                content=user_message,
                metadata={"image": image_path} if image_path else {}
            )

            # 2. Image processing (if provided)
            enhanced_message = user_message
            if image_path:
                enhanced_message = await self._process_image(user_message, image_path)

            # 3. Route message
            routing_response = await self.router.process(enhanced_message)
            routing_data = routing_response.metadata or {}
            target_agent_id = routing_data.get("target_agent")

            if not target_agent_id or target_agent_id not in self.agents:
                # Fallback
                target_agent_id = "discovery"

            # 4. Get specialized agent
            agent = self.agents[target_agent_id]

            # 5. Process with specialized agent
            context = {
                "include_context": True,
                "routing_confidence": routing_data.get("confidence", 0.5)
            }
            agent_response = await agent.process(enhanced_message, context)

            # 6. Format output
            output = {
                "response": agent_response.to_user_message(),
                "agent_id": agent_response.agent_id,
                "agent_name": agent_response.agent_name,
                "confidence": agent_response.confidence,
                "status": agent_response.status.value,
                "metadata": agent_response.metadata or {}
            }

            # 7. Add debug info if requested
            if debug_mode:
                output["debug"] = {
                    "routing_decision": routing_data,
                    "agent_info": agent.get_agent_info(),
                    "routing_traces": self.memory_manager.get_routing_history(limit=3)
                }

            return output

        except Exception as e:
            print(f"Orchestrator error: {e}")
            return {
                "response": "I encountered an error. Please try again.",
                "agent_id": "orchestrator",
                "agent_name": "System",
                "status": "error",
                "error": str(e)
            }

    async def _process_image(self, message: str, image_path: str) -> str:
        """
        Process image and enhance user message
        
        Simulates:
        1. Vision model analysis
        2. OCR text extraction
        3. Combined interpretation
        """
        # In production, would call vision LLM and OCR
        # For now, return enhanced message
        
        enhancement = f"\n[Image Analysis]\nReceived image: {image_path}"
        return message + enhancement

    def get_orchestrator_status(self) -> Dict[str, Any]:
        """Get status of all agents"""
        status = {
            "router": self.router.get_agent_info(),
            "agents": {},
            "manager_status": {
                "llm_manager": self._get_llm_status(),
                "memory": {
                    "messages": len(self.memory_manager.conversation_history),
                    "routing_decisions": len(self.memory_manager.routing_traces)
                }
            }
        }

        for agent_id, agent in self.agents.items():
            status["agents"][agent_id] = agent.get_agent_info()

        return status

    def _get_llm_status(self) -> Dict[str, Any]:
        """Get LLM manager status"""
        status = {}
        providers = self.llm_manager.list_providers()
        
        for provider in providers:
            api_key = self.llm_manager.get_api_key(provider)
            status[provider] = {
                "configured": bool(api_key),
                "models": self.llm_manager.list_models(provider)
            }
        
        return status

    def get_routing_statistics(self) -> Dict[str, Any]:
        """Get routing statistics"""
        return self.router.get_routing_stats()

    def get_session_summary(self) -> Dict[str, Any]:
        """Get session information"""
        return self.memory_manager.get_session_summary()

    def export_session(self, filepath: str) -> bool:
        """Export session to file"""
        return self.memory_manager.export_session(filepath)

    def reset_session(self):
        """Reset for new session"""
        self.memory_manager.clear_history()

    # Configuration management
    def set_agent_model(self, agent_id: str, provider: str, model: str) -> bool:
        """Change model for an agent"""
        if self.llm_manager.set_agent_model(agent_id, provider, model):
            if agent_id in self.agents:
                # Reinitialize agent with new config
                self._reinit_agent(agent_id)
            return True
        return False

    def _reinit_agent(self, agent_id: str):
        """Reinitialize a specific agent"""
        agent_classes = {
            "router": RouterAgent,
            "identity": IdentityAgent,
            "discovery": DiscoveryAgent,
            "pricing": PricingAgent,
            "loyalty": LoyaltyAgent,
            "checkout": CheckoutAgent
        }

        agent_class = agent_classes.get(agent_id)
        if agent_class:
            self.agents[agent_id] = agent_class(
                self.llm_manager,
                self.prompt_manager,
                self.memory_manager
            )

    def update_prompt(self, agent_id: str, new_prompt: str) -> bool:
        """Update prompt for an agent"""
        prompt_section = f"{agent_id}_prompt" if agent_id != "router" else "router_prompt"
        if self.prompt_manager.edit_prompt_section(prompt_section, new_prompt):
            # Reinitialize agent to load new prompt
            self._reinit_agent(agent_id)
            return True
        return False

    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Get agent instance"""
        return self.agents.get(agent_id)

    def get_all_agents(self) -> Dict[str, BaseAgent]:
        """Get all agent instances"""
        return self.agents.copy()


# Singleton orchestrator instance
_orchestrator = None


def get_orchestrator() -> AgentOrchestrator:
    """Get or create orchestrator singleton"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = AgentOrchestrator()
    return _orchestrator


def reset_orchestrator():
    """Reset orchestrator (for new session)"""
    global _orchestrator
    _orchestrator = None
