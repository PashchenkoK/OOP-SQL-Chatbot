# 🤖 SQL Chatbot — OOP Pet Project

## Project Description

A conversational AI chatbot that answers questions about a database using natural language.
Built with Python OOP principles, LLM function calling, and Streamlit UI.

## Key Features

- Natural language to SQL conversion via LLM function calling
- Full conversation history management
- SQLite database with sample e-commerce data
- Clean OOP architecture — easy to extend and maintain

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Core language |
| SQLite | Database |
| Databricks / EPAM DIAL | LLM endpoint |
| Streamlit | UI |
| OOP Design | Architecture |

## OOP Concepts Demonstrated

| Concept | Where Used |
|---|---|
| Classes & Objects | DatabaseManager, ChatBot, ConversationHistory |
| Encapsulation | Private methods `_init_db`, `_call_llm` |
| Inheritance | `StreamlitChatBot` extends `ChatBot` |
| Abstraction | `BaseChatBot` abstract class |

## Project Structure

```
chatbot_oop/
├── database.py          ← DatabaseManager class
├── conversation.py      ← ConversationHistory class
├── chatbot.py           ← BaseChatBot + ChatBot classes
├── app.py               ← StreamlitChatBot (inherits ChatBot)
├── tools.py             ← LLM tools definition
└── requirements.txt
```

## Example Usage

```
User:  "How many customers do we have?"
Bot:   Calls execute_sql_query("SELECT COUNT(*) FROM customers")
       "We have 5 customers in our database."

User:  "What is the total revenue?"
Bot:   Calls execute_sql_query("SELECT SUM(amount) FROM orders")
       "The total revenue is $3,040.00"
```

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
