"""
Base Agent - Foundation class for all specialized agents
Handles LLM interaction, tool calling, and response formatting
"""

import json
from typing import Dict, Optional, List, Any
from dataclasses import dataclass
from abc import ABC, abstractmethod
from enum import Enum

from core.llm_manager import LLMManager, LLMConfig
from core.prompt_manager import PromptManager
from core.memory_manager import MemoryManager, AgentType


class AgentStatus(Enum):
    """Agent status"""
    IDLE = "idle"
    PROCESSING = "processing"
    ERROR = "error"
    SUCCESS = "success"


@dataclass
class AgentResponse:
    """Structured response from agent"""
    agent_id: str
    agent_name: str
    content: str
    status: AgentStatus
    confidence: float = 1.0
    tool_calls: List[Dict] = None
    metadata: Dict[str, Any] = None
    error: Optional[str] = None

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "agent_id": self.agent_id,
            "agent_name": self.agent_name,
            "content": self.content,
            "status": self.status.value,
            "confidence": self.confidence,
            "tool_calls": self.tool_calls or [],
            "metadata": self.metadata or {},
            "error": self.error
        }

    def to_user_message(self) -> str:
        """Format response for user display"""
        message = self.content
        if self.agent_id != "router":  # Don't show agent name for router
            message += f"\n\n_Response from {self.agent_name} Agent_"
        return message


class BaseAgent(ABC):
    """
    Base class for all specialized agents
    
    Subclasses should implement:
    - Agent-specific tool loading
    - Response parsing/formatting
    - Fallback handling
    """

    # Agent configuration
    AGENT_ID: str = "base"
    AGENT_NAME: str = "Base Agent"
    AGENT_DESCRIPTION: str = "Base agent class"
    DEFAULT_TOOLS: List[str] = []

    def __init__(
        self,
        llm_manager: LLMManager,
        prompt_manager: PromptManager,
        memory_manager: MemoryManager,
        agent_id: Optional[str] = None
    ):
        """Initialize base agent"""
        self.agent_id = agent_id or self.AGENT_ID
        self.agent_name = self.AGENT_NAME
        self.agent_description = self.AGENT_DESCRIPTION

        self.llm_manager = llm_manager
        self.prompt_manager = prompt_manager
        self.memory_manager = memory_manager

        # Get agent configuration
        self.config = llm_manager.get_agent_config(self.agent_id)
        
        # Load prompt
        if self.agent_id == "router":
            self.system_prompt = prompt_manager.get_router_prompt()
        else:
            self.system_prompt = prompt_manager.get_agent_prompt(self.agent_id)

        # Load tools (override in subclasses)
        self.tools = self._load_tools()

    @abstractmethod
    def _load_tools(self) -> List[Dict]:
        """Load tools available to this agent
        
        Should return list of tool definitions in OpenAI format
        Override in subclasses
        """
        return []

    async def process(
        self,
        user_message: str,
        context: Optional[Dict] = None
    ) -> AgentResponse:
        """Main agent processing method"""
        try:
            # Prepare messages
            messages = self._prepare_messages(user_message, context)

            # Call LLM
            llm_response = await self._call_llm(messages)

            # Parse response
            result = self._parse_response(llm_response)

            # Record in memory
            self.memory_manager.add_message(
                role="assistant",
                content=result.content,
                agent=AgentType[self.agent_id.upper()],
                metadata={"provider": self.config.provider, "model": self.config.model}
            )

            return result

        except Exception as e:
            error_msg = f"Agent {self.agent_id} error: {str(e)}"
            return AgentResponse(
                agent_id=self.agent_id,
                agent_name=self.agent_name,
                content="I encountered an error processing your request. Please try again.",
                status=AgentStatus.ERROR,
                error=error_msg
            )

    def _prepare_messages(self, user_message: str, context: Optional[Dict]) -> List[Dict]:
        """Prepare messages for LLM call"""
        messages = []

        # Add recent context
        if context and context.get("include_context"):
            context_summary = self.memory_manager.get_shopping_context_summary()
            messages.append({
                "role": "user",
                "content": f"Context:\n{context_summary}"
            })

        # Add message
        messages.append({
            "role": "user",
            "content": user_message
        })

        return messages

    async def _call_llm(self, messages: List[Dict]) -> Dict:
        """Call the LLM provider
        
        This is a simplified example - real implementation would use actual LLM client
        Subclasses can override for custom behavior
        """
        # This is where you'd actually call the LLM
        # For now, returning a mock response
        # In real implementation:
        # - Use self.config to get provider/model
        # - Use llm_manager to get client
        # - Make actual API call
        
        return {
            "content": "Mock LLM response",
            "model": self.config.model,
            "provider": self.config.provider
        }

    def _parse_response(self, llm_response: Dict) -> AgentResponse:
        """Parse LLM response into AgentResponse
        
        Override in subclasses for custom parsing
        """
        return AgentResponse(
            agent_id=self.agent_id,
            agent_name=self.agent_name,
            content=llm_response.get("content", "No response"),
            status=AgentStatus.SUCCESS,
            metadata={
                "provider": self.config.provider,
                "model": self.config.model
            }
        )

    def get_agent_info(self) -> Dict:
        """Get agent information"""
        return {
            "id": self.agent_id,
            "name": self.agent_name,
            "description": self.agent_description,
            "provider": self.config.provider,
            "model": self.config.model,
            "tools": [t.get("name", "unknown") for t in self.tools],
            "enabled": self.config.enabled
        }


class ResponseFormatter:
    """Utility for formatting agent responses"""

    @staticmethod
    def format_for_chat(response: AgentResponse, show_agent: bool = True) -> str:
        """Format response for chat display"""
        message = response.content

        if show_agent and response.agent_id != "router":
            confidence_indicator = "✓" if response.confidence > 0.8 else "→"
            message += f"\n\n{confidence_indicator} _{response.agent_name} Agent_"

        return message

    @staticmethod
    def format_with_confidence(response: AgentResponse) -> str:
        """Format response with confidence score (debug mode)"""
        message = response.content
        message += f"\n\n_Agent: {response.agent_name}_"
        message += f"\n_Confidence: {response.confidence:.0%}_"
        message += f"\n_Model: {response.config.model if hasattr(response, 'config') else 'unknown'}_"
        return message

    @staticmethod
    def format_error(response: AgentResponse) -> str:
        """Format error response"""
        return f"⚠️ {response.content}\n_(Error in {response.agent_name} Agent)_"


class AgentConfig:
    """Configuration for an agent"""
    
    def __init__(
        self,
        agent_id: str,
        agent_name: str,
        provider: str = "anthropic",
        model: str = "claude-sonnet-4-20250514",
        temperature: float = 0.7,
        max_tokens: int = 2048,
        tools_enabled: bool = False,
        enabled: bool = True
    ):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.provider = provider
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.tools_enabled = tools_enabled
        self.enabled = enabled

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "agent_id": self.agent_id,
            "agent_name": self.agent_name,
            "provider": self.provider,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "tools_enabled": self.tools_enabled,
            "enabled": self.enabled
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "AgentConfig":
        """Create from dictionary"""
        return cls(**data)
