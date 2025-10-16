import sqlite3
from datetime import datetime


class DatabaseManager:
    def __init__(self, db_name="exchange.db"):
        self.db_name = db_name
        self._initialize_database()

    def _initialize_database(self):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT NOT NULL,
                    grams REAL NOT NULL,
                    price_per_gram REAL NOT NULL,
                    total_pln REAL NOT NULL,
                    date_time TEXT NOT NULL
                )
            """)
            c.execute("""
                CREATE TABLE IF NOT EXISTS gold_price_cache (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    price REAL NOT NULL,
                    last_updated TEXT NOT NULL
                )
            """)
            conn.commit()

    def save_transaction(self, trans_type, grams, price_per_gram, total_pln):
        total_pln = float(round(total_pln, 2))
        grams = float(round(grams, 4))
        price_per_gram = float(round(price_per_gram, 2))
        date_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                INSERT INTO transactions (type, grams, price_per_gram, total_pln, date_time)
                VALUES (?, ?, ?, ?, ?)
            """, (trans_type, grams, price_per_gram, total_pln, date_time))
            conn.commit()

    def get_transactions(self, limit=None):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            if limit:
                c.execute("SELECT * FROM transactions ORDER BY id DESC LIMIT ?", (limit,))
            else:
                c.execute("SELECT * FROM transactions ORDER BY id DESC")
            return c.fetchall()

    def get_inventory(self):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT SUM(grams) FROM transactions WHERE type='Kupno'")
            total_buy = c.fetchone()[0] or 0
            c.execute("SELECT SUM(grams) FROM transactions WHERE type='Sprzedaż'")
            total_sell = c.fetchone()[0] or 0
            return total_buy, total_sell, total_buy - total_sell

    def get_exchange_result(self):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT SUM(total_pln) FROM transactions WHERE type='Sprzedaż'")
            total_sell = c.fetchone()[0] or 0
            c.execute("SELECT SUM(total_pln) FROM transactions WHERE type='Kupno'")
            total_buy = c.fetchone()[0] or 0
            return total_sell, total_buy, total_sell - total_buy

    def save_cached_price(self, price):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                INSERT INTO gold_price_cache (id, price, last_updated)
                VALUES (1, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    price=excluded.price,
                    last_updated=excluded.last_updated
            """, (price, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()

    def get_cached_price(self):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT price, last_updated FROM gold_price_cache WHERE id=1")
            return c.fetchone()

    def get_recent_transactions(self, limit=10):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute(
                "SELECT id, type, grams, price_per_gram, total_pln, date_time "
                "FROM transactions ORDER BY id DESC LIMIT ?",
                (limit,)
            )
            return c.fetchall()
