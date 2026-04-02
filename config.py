"""
LLM Provider Configuration Management
Supports multiple LLM providers: Claude, GPT-4, GPT-3.5
"""

import os
import json
from pathlib import Path
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()

CONFIG_DIR = Path(__file__).parent / ".config"
CONFIG_FILE = CONFIG_DIR / "llm_config.json"

# Ensure config directory exists
CONFIG_DIR.mkdir(exist_ok=True)


DEFAULT_CONFIG = {
    "active_provider": "claude",
    "providers": {
        "claude": {
            "name": "Claude (Anthropic)",
            "enabled": True,
            "api_key": os.getenv("ANTHROPIC_API_KEY", ""),
            "models": [
                "claude-sonnet-4-20250514",
                "claude-opus-4-1-20250805",
                "claude-3-5-sonnet-20241022",
            ],
            "active_model": "claude-sonnet-4-20250514",
            "max_tokens": 1024,
            "temperature": 0.7,
        },
        "gpt-4": {
            "name": "GPT-4 (OpenAI)",
            "enabled": False,
            "api_key": os.getenv("OPENAI_API_KEY", ""),
            "models": [
                "gpt-4-turbo",
                "gpt-4",
                "gpt-4-32k",
            ],
            "active_model": "gpt-4-turbo",
            "max_tokens": 2048,
            "temperature": 0.7,
        },
        "gpt-3.5": {
            "name": "GPT-3.5 (OpenAI)",
            "enabled": False,
            "api_key": os.getenv("OPENAI_API_KEY", ""),
            "models": [
                "gpt-3.5-turbo",
                "gpt-3.5-turbo-16k",
            ],
            "active_model": "gpt-3.5-turbo",
            "max_tokens": 1024,
            "temperature": 0.7,
        },
        "gemini": {
            "name": "Gemini (Google)",
            "enabled": False,
            "api_key": os.getenv("GOOGLE_API_KEY", ""),
            "models": [
                "gemini-2.0-flash",
                "gemini-1.5-pro",
            ],
            "active_model": "gemini-2.0-flash",
            "max_tokens": 1024,
            "temperature": 0.7,
        },
        "llama": {
            "name": "Llama 2 (Meta)",
            "enabled": False,
            "api_key": os.getenv("TOGETHER_API_KEY", ""),
            "models": [
                "meta-llama/Llama-2-70b-chat-hf",
                "meta-llama/Llama-2-13b-chat-hf",
            ],
            "active_model": "meta-llama/Llama-2-70b-chat-hf",
            "max_tokens": 1024,
            "temperature": 0.7,
        },
    },
}


def load_config() -> Dict:
    """Load LLM configuration from file or use defaults."""
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r") as f:
                config = json.load(f)
                # Merge with defaults to ensure new providers are included
                for provider in DEFAULT_CONFIG["providers"]:
                    if provider not in config["providers"]:
                        config["providers"][provider] = DEFAULT_CONFIG["providers"][provider]
                return config
        except Exception as e:
            print(f"Error loading config: {e}")
    
    return DEFAULT_CONFIG.copy()


def save_config(config: Dict) -> bool:
    """Save LLM configuration to file."""
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False


def get_active_provider() -> str:
    """Get the currently active LLM provider."""
    config = load_config()
    return config.get("active_provider", "claude")


def set_active_provider(provider: str) -> bool:
    """Set the active LLM provider."""
    config = load_config()
    if provider not in config["providers"]:
        return False
    config["active_provider"] = provider
    return save_config(config)


def get_provider_config(provider: str) -> Optional[Dict]:
    """Get configuration for a specific provider."""
    config = load_config()
    return config["providers"].get(provider)


def update_provider_config(provider: str, updates: Dict) -> bool:
    """Update configuration for a specific provider."""
    config = load_config()
    if provider not in config["providers"]:
        return False
    
    config["providers"][provider].update(updates)
    return save_config(config)


def set_api_key(provider: str, api_key: str) -> bool:
    """Set API key for a provider."""
    return update_provider_config(provider, {"api_key": api_key})


def get_api_key(provider: str) -> str:
    """Get API key for a provider."""
    config = get_provider_config(provider)
    return config.get("api_key", "") if config else ""


def list_enabled_providers() -> List[str]:
    """List all enabled providers."""
    config = load_config()
    return [p for p, c in config["providers"].items() if c.get("enabled", False)]


def list_all_providers() -> List[str]:
    """List all available providers."""
    config = load_config()
    return list(config["providers"].keys())


def enable_provider(provider: str) -> bool:
    """Enable a provider."""
    return update_provider_config(provider, {"enabled": True})


def disable_provider(provider: str) -> bool:
    """Disable a provider."""
    return update_provider_config(provider, {"enabled": False})


def get_provider_info(provider: str) -> Optional[Dict]:
    """Get provider information."""
    config = load_config()
    if provider not in config["providers"]:
        return None
    
    prov = config["providers"][provider]
    return {
        "name": prov.get("name"),
        "enabled": prov.get("enabled"),
        "has_api_key": bool(prov.get("api_key")),
        "models": prov.get("models", []),
        "active_model": prov.get("active_model"),
    }


def set_active_model(provider: str, model: str) -> bool:
    """Set active model for a provider."""
    config = load_config()
    if provider not in config["providers"]:
        return False
    if model not in config["providers"][provider].get("models", []):
        return False
    
    config["providers"][provider]["active_model"] = model
    return save_config(config)


def get_all_config() -> Dict:
    """Get the entire configuration."""
    return load_config()


def reset_config() -> bool:
    """Reset configuration to defaults."""
    return save_config(DEFAULT_CONFIG.copy())
