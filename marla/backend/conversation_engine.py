"""
Abstract base class for conversation engines.

This defines the interface that both Claude and OpenAI implementations follow.
Enforces clean separation between conversation logic and specific API implementations.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Tuple


class ConversationEngine(ABC):
    """
    Base class for conversation engines.

    All conversation engines must implement send_message() which:
    - Takes a user message and conversation history
    - Returns the assistant's response and metadata about the interaction
    """

    @abstractmethod
    def send_message(self, message: str, history: List[Dict[str, str]]) -> Tuple[str, Dict]:
        """
        Send a message and get a response.

        Args:
            message: The user's message text
            history: List of previous messages in format [{"role": "user/assistant", "content": "..."}]

        Returns:
            Tuple of (response_text, metadata)

            metadata contains:
                - model: Name of the model used
                - tokens_in: Input tokens (if available)
                - tokens_out: Output tokens (if available)
                - latency_ms: Response time in milliseconds
        """
        pass

    def format_history(self, history: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Helper to format history in a consistent way.
        Can be overridden by subclasses if needed.
        """
        return history
