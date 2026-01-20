"""
Dual-format logging system for Marla conversations.

Writes both human-readable markdown transcripts and CSV data for analysis.
This is foundational to the THoB methodology - complete transparency,
enabling both immediate qualitative review and scaled quantitative analysis.
"""

import os
import csv
from datetime import datetime
from typing import Dict


class ConversationLogger:
    """
    Logs conversations in two formats simultaneously:
    1. Markdown transcripts - for human reading and qualitative analysis
    2. CSV exports - for quantitative analysis and scaling
    """

    def __init__(self, log_dir: str = "../logs"):
        """
        Initialize logger with paths to both log formats.

        Args:
            log_dir: Base directory for logs (default: ../logs)
        """
        self.transcript_dir = os.path.join(log_dir, "transcripts")
        self.csv_dir = os.path.join(log_dir, "csv")

        # Ensure directories exist
        os.makedirs(self.transcript_dir, exist_ok=True)
        os.makedirs(self.csv_dir, exist_ok=True)

        # CSV file path (one file per day)
        date_str = datetime.now().strftime("%Y-%m-%d")
        self.csv_path = os.path.join(self.csv_dir, f"conversations_{date_str}.csv")

        # Initialize CSV if it doesn't exist
        self._init_csv()

    def _init_csv(self):
        """Initialize CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    "timestamp",
                    "conversation_id",
                    "turn",
                    "role",
                    "message",
                    "tokens_in",
                    "tokens_out",
                    "latency_ms",
                    "model"
                ])

    def start_conversation(self, conversation_id: str, user_name: str = "User") -> str:
        """
        Start a new conversation - creates transcript file.

        Args:
            conversation_id: Unique identifier for this conversation
            user_name: Name of the user (default: "User")

        Returns:
            Path to the transcript file
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        transcript_path = os.path.join(
            self.transcript_dir,
            f"{conversation_id}.md"
        )

        # Create transcript header
        with open(transcript_path, 'w', encoding='utf-8') as f:
            f.write(f"# Conversation with {user_name}\n")
            f.write(f"**Started:** {timestamp}\n")
            f.write(f"**Conversation ID:** {conversation_id}\n\n")
            f.write("---\n\n")

        return transcript_path

    def log_turn(
        self,
        conversation_id: str,
        turn: int,
        user_message: str,
        assistant_message: str,
        metadata: Dict
    ):
        """
        Log a complete conversation turn to both formats.

        Args:
            conversation_id: Unique conversation identifier
            turn: Turn number (1, 2, 3...)
            user_message: What the user said
            assistant_message: What the assistant responded
            metadata: Dict with tokens_in, tokens_out, latency_ms, model
        """
        timestamp = datetime.now()
        timestamp_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")
        timestamp_iso = timestamp.isoformat()

        # 1. Append to markdown transcript
        transcript_path = os.path.join(
            self.transcript_dir,
            f"{conversation_id}.md"
        )

        with open(transcript_path, 'a', encoding='utf-8') as f:
            f.write(f"## Turn {turn} ({timestamp_str})\n\n")
            f.write(f"**User:** {user_message}\n\n")
            f.write(f"**Marla:** {assistant_message}\n\n")
            f.write(
                f"*Model: {metadata.get('model', 'unknown')} | "
                f"Tokens: {metadata.get('tokens_out', 0)} | "
                f"Latency: {metadata.get('latency_ms', 0)}ms*\n\n"
            )
            f.write("---\n\n")

        # 2. Append to CSV (two rows: user turn, assistant turn)
        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # User message row
            writer.writerow([
                timestamp_iso,
                conversation_id,
                turn,
                "user",
                user_message,
                0,  # users don't have token counts
                0,
                0,
                "n/a"
            ])

            # Assistant message row
            writer.writerow([
                timestamp_iso,
                conversation_id,
                turn,
                "assistant",
                assistant_message,
                metadata.get('tokens_in', 0),
                metadata.get('tokens_out', 0),
                metadata.get('latency_ms', 0),
                metadata.get('model', 'unknown')
            ])

    def end_conversation(self, conversation_id: str):
        """
        Mark conversation as complete in transcript.

        Args:
            conversation_id: Unique conversation identifier
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        transcript_path = os.path.join(
            self.transcript_dir,
            f"{conversation_id}.md"
        )

        with open(transcript_path, 'a', encoding='utf-8') as f:
            f.write(f"\n**Ended:** {timestamp}\n")
