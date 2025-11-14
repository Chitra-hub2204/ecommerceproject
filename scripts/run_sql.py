from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Sequence

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "ecommerce.db"
SQL_PATH = BASE_DIR / "sql" / "order_revenue_by_customer.sql"


def clean_sql(sql_text: str) -> str:
    statements = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        statements.append(line)
    return "\n".join(statements)


def format_table(headers: Sequence[str], rows: Iterable[Sequence]) -> str:
    rows = list(rows)
    widths = [len(h) for h in headers]

    for row in rows:
        for idx, value in enumerate(row):
            widths[idx] = max(widths[idx], len(str(value)))

    def format_row(values: Sequence) -> str:
        return " | ".join(str(value).ljust(widths[idx]) for idx, value in enumerate(values))

    separator = "-+-".join("-" * width for width in widths)
    lines = [format_row(headers), separator]
    for row in rows:
        lines.append(format_row(row))
    return "\n".join(lines)


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found at {DB_PATH}")
    if not SQL_PATH.exists():
        raise FileNotFoundError(f"SQL file not found at {SQL_PATH}")

    sql = clean_sql(SQL_PATH.read_text(encoding="utf-8"))
    if not sql:
        raise ValueError(f"No executable SQL found in {SQL_PATH}")

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(sql)
        headers = [col[0] for col in cursor.description]
        rows = cursor.fetchall()

    if not rows:
        print("Query executed successfully, but no rows were returned.")
        return

    print(format_table(headers, rows))


if __name__ == "__main__":
    main()

