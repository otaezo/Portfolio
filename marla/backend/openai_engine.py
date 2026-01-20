"""
OpenAI conversation engine implementation.

Uses OpenAI's official Python SDK to interact with GPT models.
"""

import time
from typing import List, Dict, Tuple
from openai import OpenAI

from conversation_engine import ConversationEngine


class OpenAIEngine(ConversationEngine):
    """
    Conversation engine using GPT via OpenAI API.
    """

    def __init__(self, api_key: str, model: str, max_tokens: int = 1024):
        """
        Initialize OpenAI engine.

        Args:
            api_key: OpenAI API key
            model: Model name (e.g., "gpt-4", "gpt-3.5-turbo")
            max_tokens: Maximum tokens in response
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens

    def send_message(self, message: str, history: List[Dict[str, str]]) -> Tuple[str, Dict]:
        """
        Send message to GPT and get response.

        Args:
            message: User's message
            history: Previous conversation history

        Returns:
            Tuple of (response_text, metadata)
        """
        start_time = time.time()

        # Build messages array from history + new message
        messages = history + [{"role": "user", "content": message}]

        # Call OpenAI API
        response = self.client.chat.completions.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=messages
        )

        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)

        # Extract response text
        response_text = response.choices[0].message.content

        # Build metadata
        metadata = {
            "model": self.model,
            "tokens_in": response.usage.prompt_tokens,
            "tokens_out": response.usage.completion_tokens,
            "latency_ms": latency_ms
        }

        return response_text, metadata
