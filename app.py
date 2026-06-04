"""
app.py — StreamlitChatBot class + Streamlit UI

OOP concepts:
- Inheritance — StreamlitChatBot extends ChatBot
- Method overriding — перевизначаємо reset()
"""

import os
import logging
import streamlit as st

from database import DatabaseManager
from chatbot import ChatBot

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ─── StreamlitChatBot (наслідування від ChatBot) ──────────────────

class StreamlitChatBot(ChatBot):
    """
    Extends ChatBot with Streamlit session state management.
    Demonstrates inheritance — додаємо UI логіку без зміни базового класу.
    """

    def __init__(self, endpoint: str, db_manager: DatabaseManager):
        super().__init__(endpoint, db_manager)   # викликаємо батьківський __init__
        self._init_session_state()

    def _init_session_state(self):
        """Initialize Streamlit session state."""
        if "messages" not in st.session_state:
            st.session_state.messages = []

    def reset(self):
        """Override reset — also clears Streamlit session state."""
        super().reset()                          # викликаємо батьківський reset()
        st.session_state.messages = []
        logger.info("Streamlit session cleared")

    def render(self):
        """Render full Streamlit UI."""
        st.title("🗄️ SQL Database Chatbot")
        st.markdown(
            "Ask me anything about the database!\n\n"
            "**Examples:** *How many customers do we have? "
            "What is the total revenue? Show top products.*"
        )

        # Кнопка очистити
        if st.button("🗑️ Clear conversation"):
            self.reset()
            st.rerun()

        # Показуємо попередні повідомлення
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Приймаємо нове питання
        if prompt := st.chat_input("Ask about the database..."):
            # Показуємо питання
            st.session_state.messages.append({
                "role": "user",
                "content": prompt
            })
            with st.chat_message("user"):
                st.markdown(prompt)

            # Отримуємо відповідь
            with st.chat_message("assistant"):
                with st.spinner("Querying database..."):
                    try:
                        response = self.chat(prompt)
                        st.markdown(response)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response
                        })
                    except Exception as e:
                        error = f"Error: {str(e)}"
                        st.error(error)
                        logger.error(error)


# ─── Entry Point ──────────────────────────────────────────────────

def main():
    SERVING_ENDPOINT = os.getenv("SERVING_ENDPOINT")
    assert SERVING_ENDPOINT, "Set SERVING_ENDPOINT environment variable"

    # Створюємо об'єкти
    db = DatabaseManager(db_path="chatbot.db")
    bot = StreamlitChatBot(endpoint=SERVING_ENDPOINT, db_manager=db)

    # Запускаємо UI
    bot.render()


if __name__ == "__main__":
    main()
