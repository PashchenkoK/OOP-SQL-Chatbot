"""
conversation.py — ConversationHistory class

OOP concepts:
- Encapsulation — зберігає і керує історією
- Single Responsibility — відповідає тільки за історію розмови
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Message:
    """Represents a single message in conversation."""
    role: str      # "system" | "user" | "assistant" | "tool"
    content: str
    tool_call_id: Optional[str] = None


class ConversationHistory:
    """
    Manages conversation history for LLM context.
    Keeps track of all messages between user and assistant.
    """

    def __init__(self, system_prompt: str):
        self._messages = []                          # приватний атрибут
        self._system_prompt = system_prompt
        self.add_system(system_prompt)

    # ─── Private Methods ───────────────────────────────────────────

    def _format_for_llm(self) -> list[dict]:
        """Convert messages to LLM-compatible format."""
        return [
            {"role": msg.role, "content": msg.content}
            for msg in self._messages
        ]

    # ─── Public Methods ────────────────────────────────────────────

    def add_system(self, content: str):
        self._messages.append(Message(role="system", content=content))

    def add_user(self, content: str):
        self._messages.append(Message(role="user", content=content))

    def add_assistant(self, content: str):
        self._messages.append(Message(role="assistant", content=content))

    def add_tool_result(self, content: str, tool_call_id: str):
        self._messages.append(
            Message(role="tool", content=content, tool_call_id=tool_call_id)
        )

    def get_messages(self) -> list[dict]:
        """Return messages formatted for LLM API."""
        return self._format_for_llm()

    def get_display_messages(self) -> list[dict]:
        """Return only user/assistant messages for UI display."""
        return [
            {"role": msg.role, "content": msg.content}
            for msg in self._messages
            if msg.role in ("user", "assistant")
        ]

    def clear(self):
        """Reset conversation keeping system prompt."""
        self._messages = []
        self.add_system(self._system_prompt)

    def __len__(self):
        return len(self._messages)

    def __repr__(self):
        return f"ConversationHistory({len(self._messages)} messages)"
