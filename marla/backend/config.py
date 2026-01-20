"""
Configuration for Marla conversational AI system.

This file controls which model (Claude or GPT) is actively used.
Switch between models by changing ACTIVE_MODEL.
"""

import os

# Switch between "claude" and "openai" to test different models
ACTIVE_MODEL = "claude"  # Change to "openai" to use GPT

MODEL_CONFIGS = {
    "claude": {
        "model": "claude-3-5-sonnet-20241022",
        "api_key_env": "ANTHROPIC_API_KEY",
        "max_tokens": 1024,
    },
    "openai": {
        "model": "gpt-4",
        "api_key_env": "OPENAI_API_KEY",
        "max_tokens": 1024,
    }
}

def get_active_config():
    """Returns the configuration for the currently active model."""
    if ACTIVE_MODEL not in MODEL_CONFIGS:
        raise ValueError(f"Invalid ACTIVE_MODEL: {ACTIVE_MODEL}. Must be 'claude' or 'openai'.")

    config = MODEL_CONFIGS[ACTIVE_MODEL].copy()
    api_key = os.getenv(config["api_key_env"])

    if not api_key:
        raise ValueError(f"Missing API key: {config['api_key_env']} not found in environment variables.")

    config["api_key"] = api_key
    return config

def get_active_model_name():
    """Returns the name of the currently active model."""
    return ACTIVE_MODEL
