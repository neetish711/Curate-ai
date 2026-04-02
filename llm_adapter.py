"""
LLM Provider Adapter - Abstracts different LLM providers
Supports: Claude (Anthropic), GPT-4, GPT-3.5, Gemini, Llama
"""

import os
from typing import Any, Optional
from config import (
    get_active_provider,
    get_provider_config,
    get_api_key,
    get_provider_info,
)

# Lazy imports for LLM libraries
try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None

try:
    import openai
except ImportError:
    openai = None

try:
    import warnings
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=FutureWarning)
        import google.generativeai
except ImportError:
    google = None

try:
    import together
except ImportError:
    together = None


class LLMAdapter:
    """
    Unified interface for different LLM providers.
    """

    def __init__(self, provider: Optional[str] = None):
        """Initialize adapter with a specific provider or active provider."""
        self.provider = provider or get_active_provider()
        self.config = get_provider_config(self.provider)
        
        if not self.config:
            raise ValueError(f"Provider '{self.provider}' not configured")
        
        if not self.config.get("api_key"):
            raise ValueError(f"No API key configured for '{self.provider}'")
        
        self._initialize_client()

    def _initialize_client(self):
        """Initialize the appropriate client for the provider."""
        if self.provider == "claude":
            if not Anthropic:
                raise ImportError("anthropic package not installed")
            self.client = Anthropic(api_key=self.config["api_key"])
        
        elif self.provider in ["gpt-4", "gpt-3.5"]:
            if not openai:
                raise ImportError("openai package not installed")
            self.api_key = self.config["api_key"]
        
        elif self.provider == "gemini":
            if not google:
                raise ImportError("google-generativeai package not installed")
            google.generativeai.configure(api_key=self.config["api_key"])
            self.client = google.generativeai.GenerativeModel(
                model_name=self.config.get("active_model", "gemini-2.0-flash")
            )
        
        elif self.provider == "llama":
            if not together:
                raise ImportError("together package not installed")
            self.api_key = self.config["api_key"]
        
        else:
            raise ValueError(f"Unknown provider: {self.provider}")

    def call_llm(
        self,
        messages: list,
        tools: Optional[list] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Any:
        """
        Call the LLM with unified interface.
        
        Args:
            messages: List of message dicts with "role" and "content"
            tools: Optional tools/functions for the LLM
            temperature: Temperature for response generation
            max_tokens: Maximum tokens to generate
        
        Returns:
            Response object from the provider
        """
        temperature = temperature or self.config.get("temperature", 0.7)
        max_tokens = max_tokens or self.config.get("max_tokens", 1024)

        if self.provider == "claude":
            return self._call_claude(messages, tools, temperature, max_tokens)
        
        elif self.provider in ["gpt-4", "gpt-3.5"]:
            return self._call_openai(messages, tools, temperature, max_tokens)
        
        elif self.provider == "gemini":
            return self._call_gemini(messages, temperature, max_tokens)
        
        elif self.provider == "llama":
            return self._call_llama(messages, temperature, max_tokens)
        
        else:
            raise ValueError(f"Unknown provider: {self.provider}")

    def _call_claude(
        self,
        messages: list,
        tools: Optional[list],
        temperature: float,
        max_tokens: int,
    ) -> Any:
        """Call Claude API."""
        kwargs = {
            "model": self.config.get("active_model", "claude-sonnet-4-20250514"),
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": messages,
        }
        
        if tools:
            kwargs["tools"] = tools
        
        return self.client.messages.create(**kwargs)

    def _call_openai(
        self,
        messages: list,
        tools: Optional[list],
        temperature: float,
        max_tokens: int,
    ) -> Any:
        """Call OpenAI API."""
        openai.api_key = self.api_key
        
        kwargs = {
            "model": self.config.get("active_model", "gpt-4-turbo"),
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        
        return openai.ChatCompletion.create(**kwargs)

    def _call_gemini(
        self,
        messages: list,
        temperature: float,
        max_tokens: int,
    ) -> Any:
        """Call Google Gemini API."""
        # Convert messages to Gemini format
        gemini_messages = []
        for msg in messages:
            gemini_messages.append({
                "role": msg["role"],
                "parts": [{"text": msg["content"]}]
            })
        
        return self.client.generate_content(
            gemini_messages,
            generation_config={
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            }
        )

    def _call_llama(
        self,
        messages: list,
        temperature: float,
        max_tokens: int,
    ) -> Any:
        """Call Llama via Together API."""
        # Format messages for Llama
        formatted_messages = []
        for msg in messages:
            formatted_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        return together.Complete.create(
            model=self.config.get("active_model", "meta-llama/Llama-2-70b-chat-hf"),
            messages=formatted_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            api_key=self.api_key,
        )

    def extract_text_response(self, response: Any) -> str:
        """Extract text from provider-specific response format."""
        if self.provider == "claude":
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text
        
        elif self.provider in ["gpt-4", "gpt-3.5"]:
            return response.choices[0].message.content
        
        elif self.provider == "gemini":
            return response.text
        
        elif self.provider == "llama":
            return response["output"]["choices"][0]["text"]
        
        return ""

    def get_provider_name(self) -> str:
        """Get human-readable provider name."""
        return self.config.get("name", self.provider)

    def get_active_model(self) -> str:
        """Get currently active model."""
        return self.config.get("active_model", "unknown")

    @staticmethod
    def get_available_providers() -> list:
        """Get list of all available providers."""
        from config import list_all_providers, get_provider_info
        
        providers = []
        for provider in list_all_providers():
            info = get_provider_info(provider)
            providers.append({
                "id": provider,
                "name": info["name"],
                "enabled": info["enabled"],
                "has_key": info["has_api_key"],
                "model": info["active_model"],
            })
        return providers

    @staticmethod
    def test_provider_connection(provider: str) -> tuple[bool, str]:
        """Test if a provider is properly configured and accessible."""
        try:
            info = get_provider_info(provider)
            
            if not info["enabled"]:
                return False, f"{info['name']} is disabled"
            
            if not info["has_api_key"]:
                return False, f"No API key configured for {info['name']}"
            
            # Try to initialize
            adapter = LLMAdapter(provider)
            return True, f"✓ {info['name']} is ready"
        
        except Exception as e:
            return False, f"Error: {str(e)}"
