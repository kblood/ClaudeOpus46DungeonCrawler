"""Message queue for UI display."""
from __future__ import annotations
from typing import List, Tuple
from collections import deque


class MessageLog:
    """Message log for game events."""

    def __init__(self, max_messages: int = 100):
        self.messages: deque[Tuple[str, str]] = deque(maxlen=max_messages)

    def add(self, text: str, color: str = "white") -> None:
        """Add a message to the log."""
        self.messages.append((text, color))

    def get_recent(self, count: int = 8) -> List[Tuple[str, str]]:
        """Get the most recent messages."""
        msgs = list(self.messages)
        return msgs[-count:] if len(msgs) > count else msgs

    def clear(self) -> None:
        """Clear all messages."""
        self.messages.clear()
