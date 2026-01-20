"""
Claude conversation engine implementation.

Uses Anthropic's official Python SDK to interact with Claude models.
"""

import time
from typing import List, Dict, Tuple
from anthropic import Anthropic

from conversation_engine import ConversationEngine


class ClaudeEngine(ConversationEngine):
    """
    Conversation engine using Claude via Anthropic API.
    """

    def __init__(self, api_key: str, model: str, max_tokens: int = 1024):
        """
        Initialize Claude engine.

        Args:
            api_key: Anthropic API key
            model: Model name (e.g., "claude-3-5-sonnet-20241022")
            max_tokens: Maximum tokens in response
        """
        self.client = Anthropic(api_key=api_key)
        self.model = model
        self.max_tokens = max_tokens

    def send_message(self, message: str, history: List[Dict[str, str]]) -> Tuple[str, Dict]:
        """
        Send message to Claude and get response.

        Args:
            message: User's message
            history: Previous conversation history

        Returns:
            Tuple of (response_text, metadata)
        """
        start_time = time.time()

        # Build messages array from history + new message
        messages = history + [{"role": "user", "content": message}]

        # Call Claude API
        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=messages
        )

        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)

        # Extract response text
        response_text = response.content[0].text

        # Build metadata
        metadata = {
            "model": self.model,
            "tokens_in": response.usage.input_tokens,
            "tokens_out": response.usage.output_tokens,
            "latency_ms": latency_ms
        }

        return response_text, metadata
