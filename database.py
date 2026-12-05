
import sqlite3
from pathlib import Path

# Resolve the project directory
BASE_DIR = Path(__file__).resolve().parent

# Define database location
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "trading.db"

# Ensure the data directory exists
DATA_DIR.mkdir(exist_ok=True)


def get_connection():
    """Create a connection to the trading database."""

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def initialize_database():
    """Create the required database tables."""

    conn = get_connection()

    conn.executescript("""

        CREATE TABLE IF NOT EXISTS orders (
            order_id TEXT PRIMARY KEY,
            client_id TEXT NOT NULL,
            symbol TEXT NOT NULL,
            side TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            status TEXT NOT NULL,
            reject_reason TEXT,
            latency_ms REAL,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS trades (
            trade_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL,
            executed_quantity INTEGER NOT NULL,
            execution_price REAL NOT NULL,
            booking_status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (order_id)
                REFERENCES orders(order_id)
        );

        CREATE TABLE IF NOT EXISTS fix_sessions (
            session_id TEXT PRIMARY KEY,
            sender_comp_id TEXT NOT NULL,
            target_comp_id TEXT NOT NULL,
            status TEXT NOT NULL,
            last_heartbeat TEXT,
            sequence_number INTEGER
        );

        CREATE TABLE IF NOT EXISTS incidents (
            incident_id TEXT PRIMARY KEY,
            service TEXT NOT NULL,
            title TEXT NOT NULL,
            severity TEXT NOT NULL,
            status TEXT NOT NULL,
            description TEXT,
            created_at TEXT NOT NULL
        );

    """)

    conn.commit()
    conn.close()

    print("Database initialized successfully.")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":
    initialize_database()
