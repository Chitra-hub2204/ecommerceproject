from __future__ import annotations

import csv
import sqlite3
from pathlib import Path
from typing import Iterable

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "ecommerce.db"


TABLE_SCHEMAS = {
    "users": """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            signup_date TEXT NOT NULL,
            loyalty_tier TEXT NOT NULL
        )
    """,
    "products": """
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            inventory_count INTEGER NOT NULL
        )
    """,
    "orders": """
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            order_status TEXT NOT NULL,
            order_total REAL NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """,
    "order_items": """
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL,
            line_number INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """,
    "payments": """
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            payment_method TEXT NOT NULL,
            payment_status TEXT NOT NULL,
            payment_date TEXT NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    """,
}


TABLE_CONFIG = {
    "users": {
        "file": "users.csv",
        "columns": ["user_id", "first_name", "last_name", "email", "signup_date", "loyalty_tier"],
        "converters": {"user_id": int},
    },
    "products": {
        "file": "products.csv",
        "columns": ["product_id", "name", "category", "price", "inventory_count"],
        "converters": {"product_id": int, "price": float, "inventory_count": int},
    },
    "orders": {
        "file": "orders.csv",
        "columns": ["order_id", "user_id", "order_date", "order_status", "order_total"],
        "converters": {"order_id": int, "user_id": int, "order_total": float},
    },
    "order_items": {
        "file": "order_items.csv",
        "columns": [
            "order_item_id",
            "order_id",
            "product_id",
            "quantity",
            "unit_price",
            "line_total",
            "line_number",
        ],
        "converters": {
            "order_item_id": int,
            "order_id": int,
            "product_id": int,
            "quantity": int,
            "unit_price": float,
            "line_total": float,
            "line_number": int,
        },
    },
    "payments": {
        "file": "payments.csv",
        "columns": ["payment_id", "order_id", "payment_method", "payment_status", "payment_date", "amount"],
        "converters": {"payment_id": int, "order_id": int, "amount": float},
    },
}

TABLE_LOAD_ORDER = ["users", "products", "orders", "order_items", "payments"]


def ensure_csv_exists(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Missing required CSV: {path}")


def read_rows(config: dict) -> list[tuple]:
    csv_path = DATA_DIR / config["file"]
    ensure_csv_exists(csv_path)

    converters = config.get("converters", {})
    columns = config["columns"]
    rows: list[tuple] = []

    with csv_path.open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for record in reader:
            converted = []
            for column in columns:
                value = record[column]
                if column in converters:
                    value = converters[column](value)
                converted.append(value)
            rows.append(tuple(converted))
    return rows


def set_foreign_keys(conn: sqlite3.Connection, enabled: bool) -> None:
    conn.execute(f"PRAGMA foreign_keys = {'ON' if enabled else 'OFF'};")


def clear_tables(conn: sqlite3.Connection, tables: Iterable[str]) -> None:
    for table in tables:
        conn.execute(f"DELETE FROM {table};")


def create_tables(conn: sqlite3.Connection) -> None:
    for ddl in TABLE_SCHEMAS.values():
        conn.execute(ddl)


def ingest_table(conn: sqlite3.Connection, table: str, config: dict) -> int:
    columns = config["columns"]
    placeholders = ", ".join("?" for _ in columns)
    sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
    rows = read_rows(config)
    conn.executemany(sql, rows)
    return len(rows)


def validate_foreign_keys(conn: sqlite3.Connection) -> None:
    issues = conn.execute("PRAGMA foreign_key_check;").fetchall()
    if issues:
        raise sqlite3.IntegrityError(f"Foreign key violations detected: {issues}")


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.isolation_level = None  # manual transaction control
        conn.execute("BEGIN;")
        try:
            create_tables(conn)
            set_foreign_keys(conn, False)
            clear_tables(conn, reversed(TABLE_LOAD_ORDER))
            for table in TABLE_LOAD_ORDER:
                inserted = ingest_table(conn, table, TABLE_CONFIG[table])
                print(f"Inserted {inserted} rows into {table}")
            set_foreign_keys(conn, True)
            validate_foreign_keys(conn)
            conn.execute("COMMIT;")
        except Exception:
            conn.execute("ROLLBACK;")
            raise

    print(f"SQLite database ready at {DB_PATH}")


if __name__ == "__main__":
    main()

