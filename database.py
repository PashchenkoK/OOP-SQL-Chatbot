"""
database.py — DatabaseManager class

OOP concepts:
- Class with __init__
- Encapsulation (private _init_db method)
- Single Responsibility — клас відповідає тільки за роботу з БД
"""

import sqlite3
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Manages SQLite database connections and queries.
    Encapsulates all database logic in one place.
    """

    def __init__(self, db_path: str = "chatbot.db"):
        self.db_path = db_path
        self._init_db()  # приватний метод — викликається автоматично

    # ─── Private Methods (інкапсуляція) ───────────────────────────

    def _init_db(self):
        """Initialize database with sample e-commerce data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id      INTEGER PRIMARY KEY,
                name    TEXT,
                email   TEXT,
                country TEXT
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id          INTEGER PRIMARY KEY,
                customer_id INTEGER,
                product     TEXT,
                amount      REAL,
                order_date  TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)

        # Вставляємо тестові дані якщо таблиця порожня
        cursor.execute("SELECT COUNT(*) FROM customers")
        if cursor.fetchone()[0] == 0:
            customers = [
                (1, "Alice Johnson", "alice@email.com", "USA"),
                (2, "Bob Smith",     "bob@email.com",   "UK"),
                (3, "Carol White",   "carol@email.com", "Canada"),
                (4, "David Brown",   "david@email.com", "USA"),
                (5, "Eva Green",     "eva@email.com",   "France"),
            ]
            orders = [
                (1, 1, "Laptop",     1200.00, "2024-01-15"),
                (2, 1, "Mouse",        25.00, "2024-01-20"),
                (3, 2, "Keyboard",     75.00, "2024-02-01"),
                (4, 3, "Monitor",     350.00, "2024-02-10"),
                (5, 4, "Laptop",     1100.00, "2024-03-05"),
                (6, 5, "Headphones",  200.00, "2024-03-12"),
                (7, 2, "Webcam",       90.00, "2024-03-20"),
            ]
            cursor.executemany("INSERT INTO customers VALUES (?,?,?,?)", customers)
            cursor.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", orders)

        conn.commit()
        conn.close()
        logger.info(f"Database initialized: {self.db_path}")

    # ─── Public Methods ────────────────────────────────────────────

    def execute_query(self, sql: str) -> str:
        """
        Execute SQL query and return formatted result.
        This method is exposed as LLM tool.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(sql)
            results = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            conn.close()

            if not results:
                return "No results found."

            # Форматуємо як таблицю
            rows = [" | ".join(str(v) for v in columns)]
            rows += [" | ".join(str(v) for v in row) for row in results]
            return "\n".join(rows)

        except Exception as e:
            logger.error(f"SQL Error: {e}")
            return f"SQL Error: {str(e)}"

    def get_schema(self) -> str:
        """Return database schema as string for LLM context."""
        return """
        Tables:
        - customers(id, name, email, country)
        - orders(id, customer_id, product, amount, order_date)
        """
