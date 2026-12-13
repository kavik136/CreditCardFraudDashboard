"""Load cleaned CSV tables into a constrained SQLite star schema."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUTPUTS = ROOT / "outputs"
DB_PATH = OUTPUTS / "fraud_analytics.db"

TABLE_MAP = {
    "cardholders": "dim_cardholder",
    "cards": "dim_card",
    "merchants": "dim_merchant",
    "transactions": "fact_transaction",
}


def build_database() -> Path:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    DB_PATH.unlink(missing_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript((ROOT / "sql" / "schema.sql").read_text(encoding="utf-8"))
        for source, table in TABLE_MAP.items():
            frame = pd.read_csv(CLEAN / f"{source}.csv", keep_default_na=False)
            frame.to_sql(table, conn, if_exists="append", index=False, method="multi", chunksize=1000)
        conn.commit()
        check = conn.execute("PRAGMA foreign_key_check").fetchall()
        if check:
            raise ValueError(f"Foreign-key violations found: {check[:5]}")

        sql_text = (ROOT / "sql" / "queries.sql").read_text(encoding="utf-8")
        statements = [s.strip() for s in sql_text.split(";") if s.strip()]
        for i, statement in enumerate(statements, 1):
            result = pd.read_sql_query(statement, conn)
            result.to_csv(OUTPUTS / f"query_{i:02d}.csv", index=False)

        totals = conn.execute("SELECT COUNT(*), ROUND(SUM(amount_inr), 2), SUM(is_fraud) FROM fact_transaction").fetchone()
        print(f"SQLite ready: {totals[0]:,} transactions; INR {totals[1]:,.2f} spend; {totals[2]:,} fraud labels.")
        print(f"Exported {len(statements)} business query results to {OUTPUTS}")
    return DB_PATH


if __name__ == "__main__":
    build_database()
