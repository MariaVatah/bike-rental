import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "bike_rental.db"


def get_connection(db_path=DB_PATH):
    """Create a connection to the SQLite database."""
    connection = sqlite3.connect(db_path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(db_path=DB_PATH):
    """Create all database tables and insert demo data."""

    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = get_connection(db_path)

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS operators (
                operator_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS bicycles (
                bicycle_id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand TEXT NOT NULL,
                model TEXT NOT NULL,
                hourly_rate REAL NOT NULL CHECK (hourly_rate >= 0)
            );

            CREATE TABLE IF NOT EXISTS rentals (
                rental_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                bicycle_id INTEGER NOT NULL,
                operator_id INTEGER,
                start_date TIMESTAMP NOT NULL,
                end_date TIMESTAMP,
                status TEXT NOT NULL CHECK (
                    status IN (
                        'Requested',
                        'Active',
                        'Completed',
                        'Cancelled'
                    )
                ),
                FOREIGN KEY (customer_id)
                    REFERENCES customers(customer_id),
                FOREIGN KEY (bicycle_id)
                    REFERENCES bicycles(bicycle_id),
                FOREIGN KEY (operator_id)
                    REFERENCES operators(operator_id)
            );

            CREATE TABLE IF NOT EXISTS payments (
                payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                rental_id INTEGER NOT NULL UNIQUE,
                amount REAL NOT NULL CHECK (amount >= 0),
                paid_at TIMESTAMP NOT NULL,
                confirmed BOOLEAN NOT NULL CHECK (
                    confirmed IN (0, 1)
                ),
                FOREIGN KEY (rental_id)
                    REFERENCES rentals(rental_id)
            );

            CREATE UNIQUE INDEX IF NOT EXISTS
                one_active_rental_per_bicycle
            ON rentals(bicycle_id)
            WHERE status = 'Active';
        """)

        seed_demo_data(connection)
        connection.commit()

    finally:
        connection.close()


def seed_demo_data(connection):
    """Insert sample customers, operators and bicycles."""

    connection.executemany("""
        INSERT OR IGNORE INTO customers
            (customer_id, name, email)
        VALUES (?, ?, ?)
    """, [
        (1, "Test Customer", "customer@example.com"),
        (2, "Second Customer", "second@example.com")
    ])

    connection.executemany("""
        INSERT OR IGNORE INTO operators
            (operator_id, name, email)
        VALUES (?, ?, ?)
    """, [
        (1, "Test Operator", "operator@example.com")
    ])

    connection.executemany("""
        INSERT OR IGNORE INTO bicycles
            (bicycle_id, brand, model, hourly_rate)
        VALUES (?, ?, ?, ?)
    """, [
        (1, "Trek", "FX 1", 10.0),
        (2, "Giant", "Escape 3", 12.0),
        (3, "Specialized", "Sirrus", 15.0)
    ])


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully.")