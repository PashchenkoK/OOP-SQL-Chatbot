"""
chatbot.py — BaseChatBot + ChatBot classes

OOP concepts:
- Abstract Base Class (абстракція)
- Inheritance (наслідування)
- Encapsulation (приватні методи)
- Polymorphism (різні реалізації _call_llm)
"""

import json
import logging
from abc import ABC, abstractmethod
from mlflow.deployments import get_deploy_client

from database import DatabaseManager
from conversation import ConversationHistory

logger = logging.getLogger(__name__)


# ─── Abstract Base Class (абстракція) ─────────────────────────────

class BaseChatBot(ABC):
    """
    Abstract base class for all chatbots.
    Defines interface that all chatbots must implement.
    """

    @abstractmethod
    def chat(self, user_message: str) -> str:
        """Process user message and return response."""
        pass

    @abstractmethod
    def reset(self):
        """Reset conversation history."""
        pass


# ─── Concrete ChatBot Class (наслідування від BaseChatBot) ────────

class ChatBot(BaseChatBot):
    """
    LLM-powered chatbot with SQL function calling.
    Inherits from BaseChatBot and implements all abstract methods.
    """

    SYSTEM_PROMPT_TEMPLATE = """You are a helpful data assistant.
You have access to a database with the following schema:
{schema}

Always use the execute_sql_query function to get real data.
Never make up numbers. Always query first, then summarize clearly."""

    def __init__(self, endpoint: str, db_manager: DatabaseManager):
        self.endpoint = endpoint
        self.db = db_manager
        self.tools = self._build_tools()

        # Будуємо system prompt з реальною схемою БД
        system_prompt = self.SYSTEM_PROMPT_TEMPLATE.format(
            schema=self.db.get_schema()
        )
        self.history = ConversationHistory(system_prompt)
        self._client = get_deploy_client("databricks")

        logger.info(f"ChatBot initialized with endpoint: {endpoint}")

    # ─── Private Methods (інкапсуляція) ───────────────────────────

    def _build_tools(self) -> list[dict]:
        """Build LLM tools definition for function calling."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "execute_sql_query",
                    "description": (
                        "Execute a SQL query against the database. "
                        f"Schema: {self.db.get_schema()}"
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "sql_query": {
                                "type": "string",
                                "description": "Valid SQL SELECT query"
                            }
                        },
                        "required": ["sql_query"]
                    }
                }
            }
        ]

    def _call_llm(self, messages: list, use_tools: bool = True) -> dict:
        """Call LLM endpoint and return response."""
        inputs = {
            "messages": messages,
            "max_tokens": 400
        }
        if use_tools:
            inputs["tools"] = self.tools
            inputs["tool_choice"] = "auto"

        return self._client.predict(
            endpoint=self.endpoint,
            inputs=inputs
        )

    def _extract_content(self, content) -> str:
        """Extract text from LLM response (handles reasoning models)."""
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return " ".join(
                item["text"]
                for item in content
                if item.get("type") == "text"
            )
        return str(content)

    def _handle_tool_calls(self, tool_calls: list):
        """Execute functions requested by LLM."""
        for tool_call in tool_calls:
            func_name = tool_call["function"]["name"]
            func_args = json.loads(tool_call["function"]["arguments"])

            logger.info(f"Function call: {func_name}({func_args})")

            # Виконуємо функцію
            if func_name == "execute_sql_query":
                result = self.db.execute_query(func_args["sql_query"])
            else:
                result = f"Unknown function: {func_name}"

            # Додаємо результат в історію
            self.history.add_tool_result(
                content=result,
                tool_call_id=tool_call["id"]
            )

    # ─── Public Methods (реалізація абстрактного класу) ───────────

    def chat(self, user_message: str) -> str:
        """
        Main method — process user message with function calling loop.

        Flow:
        1. Add user message to history
        2. Call LLM
        3. If tool_calls → execute functions → call LLM again
        4. Return final response
        """
        self.history.add_user(user_message)

        # Крок 1 — перший виклик LLM
        response = self._call_llm(
            messages=self.history.get_messages(),
            use_tools=True
        )
        assistant_msg = response["choices"][0]["message"]

        # Крок 2 — function calling цикл
        while assistant_msg.get("tool_calls"):
            # Додаємо відповідь асистента в історію
            self.history.add_assistant(
                content=json.dumps(assistant_msg)
            )

            # Виконуємо функції
            self._handle_tool_calls(assistant_msg["tool_calls"])

            # Повторний виклик з результатами
            response = self._call_llm(
                messages=self.history.get_messages(),
                use_tools=False
            )
            assistant_msg = response["choices"][0]["message"]

        # Крок 3 — фінальна відповідь
        final_answer = self._extract_content(assistant_msg["content"])
        self.history.add_assistant(final_answer)

        return final_answer

    def reset(self):
        """Reset conversation history."""
        self.history.clear()
        logger.info("Conversation history cleared")

    def __repr__(self):
        return f"ChatBot(endpoint={self.endpoint}, history={self.history})"
