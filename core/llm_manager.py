"""
LLM Manager - Centralized provider, key, and model management
Handles one-time API key setup and per-agent model selection
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, Any
from dataclasses import dataclass, asdict
from dotenv import load_dotenv

load_dotenv()


@dataclass
class LLMConfig:
    """Configuration for a single agent's LLM"""
    agent_id: str
    provider: str  # "anthropic", "openai", "google"
    model: str
    temperature: float = 0.7
    max_tokens: int = 2048
    enabled: bool = True


class LLMManager:
    """
    Centralized manager for LLM providers and models
    
    Features:
    - One-time API key setup via .env
    - Per-agent model selection
    - Dynamic provider switching
    - Reusable keys across all agents
    """

    DEFAULT_CONFIG = {
        "llm_providers": {
            "anthropic": {
                "name": "Anthropic Claude",
                "api_key_env": "ANTHROPIC_API_KEY",
                "available_models": [
                    "claude-opus-4-1-20250805",
                    "claude-sonnet-4-20250514",
                    "claude-3-5-sonnet-20241022",
                    "claude-3-opus-20240229"
                ],
                "default_model": "claude-sonnet-4-20250514",
                "capabilities": ["reasoning", "vision", "tool_calling"]
            },
            "openai": {
                "name": "OpenAI GPT",
                "api_key_env": "OPENAI_API_KEY",
                "available_models": [
                    "gpt-4o",
                    "gpt-4-turbo",
                    "gpt-4",
                    "gpt-3.5-turbo"
                ],
                "default_model": "gpt-4o",
                "capabilities": ["vision", "tool_calling", "fast"]
            },
            "google": {
                "name": "Google Gemini",
                "api_key_env": "GOOGLE_API_KEY",
                "available_models": [
                    "gemini-2.0-flash",
                    "gemini-1.5-pro",
                    "gemini-1.5-flash"
                ],
                "default_model": "gemini-2.0-flash",
                "capabilities": ["vision", "multimodal", "fast"]
            }
        },
        "agent_defaults": {
            "router": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"},
            "identity": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"},
            "discovery": {"provider": "openai", "model": "gpt-4o"},
            "pricing": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"},
            "loyalty": {"provider": "google", "model": "gemini-2.0-flash"},
            "checkout": {"provider": "anthropic", "model": "claude-sonnet-4-20250514"}
        }
    }

    def __init__(self, config_dir: str = None):
        """Initialize LLM Manager"""
        self.config_dir = Path(config_dir or ".config")
        self.config_dir.mkdir(exist_ok=True)
        self.config_file = self.config_dir / "llm_config.json"
        
        # Load or create config
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        else:
            self.config = self.DEFAULT_CONFIG.copy()
            self._save_config()

    def get_provider_info(self, provider: str) -> Optional[Dict]:
        """Get provider information"""
        return self.config["llm_providers"].get(provider)

    def get_api_key(self, provider: str) -> Optional[str]:
        """Get API key for provider from environment"""
        provider_info = self.get_provider_info(provider)
        if not provider_info:
            return None
        
        key_env_var = provider_info.get("api_key_env")
        return os.getenv(key_env_var)

    def set_api_key(self, provider: str, api_key: str) -> bool:
        """Set API key in .env file"""
        try:
            provider_info = self.get_provider_info(provider)
            if not provider_info:
                return False
            
            key_env_var = provider_info.get("api_key_env")
            env_file = Path(".env")
            
            # Read existing .env
            env_content = ""
            if env_file.exists():
                with open(env_file, 'r') as f:
                    env_content = f.read()
            
            # Update or add key
            lines = env_content.split('\n')
            new_lines = []
            found = False
            
            for line in lines:
                if line.startswith(f"{key_env_var}="):
                    new_lines.append(f"{key_env_var}={api_key}")
                    found = True
                elif line.strip():
                    new_lines.append(line)
            
            if not found:
                new_lines.append(f"{key_env_var}={api_key}")
            
            # Write back
            with open(env_file, 'w') as f:
                f.write('\n'.join(new_lines))
            
            # Reload env
            load_dotenv()
            return True
        except Exception as e:
            print(f"Error setting API key: {e}")
            return False

    def get_agent_config(self, agent_id: str) -> LLMConfig:
        """Get LLM configuration for an agent"""
        defaults = self.config["agent_defaults"].get(agent_id, {})
        
        provider = defaults.get("provider", "anthropic")
        model = defaults.get("model")
        
        if not model:
            provider_info = self.get_provider_info(provider)
            model = provider_info["default_model"]
        
        return LLMConfig(
            agent_id=agent_id,
            provider=provider,
            model=model
        )

    def set_agent_model(self, agent_id: str, provider: str, model: str) -> bool:
        """Set model for a specific agent"""
        try:
            # Validate provider and model exist
            provider_info = self.get_provider_info(provider)
            if not provider_info or model not in provider_info["available_models"]:
                return False
            
            # Update config
            if "agent_defaults" not in self.config:
                self.config["agent_defaults"] = {}
            
            self.config["agent_defaults"][agent_id] = {
                "provider": provider,
                "model": model
            }
            
            self._save_config()
            return True
        except Exception as e:
            print(f"Error setting agent model: {e}")
            return False

    def list_providers(self) -> list:
        """List available providers"""
        return list(self.config["llm_providers"].keys())

    def list_models(self, provider: str) -> Optional[list]:
        """List available models for a provider"""
        provider_info = self.get_provider_info(provider)
        if provider_info:
            return provider_info["available_models"]
        return None

    def validate_setup(self) -> Dict[str, bool]:
        """Validate that all providers have API keys"""
        validation = {}
        for provider in self.list_providers():
            api_key = self.get_api_key(provider)
            validation[provider] = bool(api_key)
        return validation

    def _save_config(self):
        """Save config to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)

    def get_all_config(self) -> Dict:
        """Get entire configuration"""
        return self.config

    def export_config(self, filepath: str):
        """Export configuration to file"""
        with open(filepath, 'w') as f:
            json.dump(self.config, f, indent=2)

    def import_config(self, filepath: str) -> bool:
        """Import configuration from file"""
        try:
            with open(filepath, 'r') as f:
                self.config = json.load(f)
            self._save_config()
            return True
        except Exception as e:
            print(f"Error importing config: {e}")
            return False


# Singleton instance
_llm_manager = None

def get_llm_manager():
    """Get or create LLM manager singleton"""
    global _llm_manager
    if _llm_manager is None:
        _llm_manager = LLMManager()
    return _llm_manager
