"""
SQL + visualization agent.
Uses SQLite built from CRM CSVs, asks the LLM to generate SQL, runs it,
and returns both the SQL and summarized insight.
"""
from __future__ import annotations

import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pandas as pd

from .agent import complete

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DATA_DIR / "crm.db"

# Column names that should be numeric (for coercion)
NUMERIC_COLUMNS = {"arr", "amount", "total_amount"}

# Column names that should be datetime (for parsing)
DATE_COLUMNS = {"close_date", "date", "created_at", "updated_at"}


@dataclass
class SQLAnswer:
    sql: str
    dataframe: pd.DataFrame | None
    summary: str
    error: Optional[str] = None


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Preprocess and clean a DataFrame before loading into SQLite."""
    if df.empty:
        return df

    # Strip whitespace from column names and normalize to snake_case-friendly
    df.columns = df.columns.str.strip().str.replace(r"\s+", "_", regex=True)

    # Drop rows where all values are NaN or empty
    df = df.replace("", pd.NA).replace(r"^\s*$", pd.NA, regex=True)
    df = df.dropna(how="all")

    # Drop duplicate rows
    df = df.drop_duplicates()

    for col in df.columns:
        if df[col].dtype == object or df[col].dtype.name == "string":
            # Strip leading/trailing whitespace from non-null values
            mask = df[col].notna()
            df.loc[mask, col] = df.loc[mask, col].astype(str).str.strip()
            df[col] = df[col].replace("", pd.NA)

        # Coerce known numeric columns
        if col.lower() in NUMERIC_COLUMNS:
            df[col] = pd.to_numeric(df[col], errors="coerce")

        # Parse known date columns
        if col.lower() in DATE_COLUMNS:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    return df


def _load_csv(name: str) -> pd.DataFrame:
    path = DATA_DIR / "crm" / f"{name}.csv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def _build_sqlite_db() -> None:
    accounts = _clean_dataframe(_load_csv("accounts"))
    opportunities = _clean_dataframe(_load_csv("opportunities"))
    activities = _clean_dataframe(_load_csv("activities"))
    if accounts.empty and opportunities.empty:
        raise RuntimeError("CRM CSVs not found; run fetch_maven_data.py first.")
    conn = sqlite3.connect(DB_PATH)
    try:
        if not accounts.empty:
            accounts.to_sql("accounts", conn, if_exists="replace", index=False)
        if not opportunities.empty:
            opportunities.to_sql("opportunities", conn, if_exists="replace", index=False)
        if not activities.empty:
            activities.to_sql("activities", conn, if_exists="replace", index=False)
    finally:
        conn.close()


def ensure_db() -> None:
    if not DB_PATH.exists():
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        _build_sqlite_db()


def _schema_description() -> str:
    ensure_db()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    schema_lines = []
    for table in ["accounts", "opportunities", "activities"]:
        cursor.execute(f"PRAGMA table_info({table})")
        columns = cursor.fetchall()
        if not columns:
            continue
        cols = ", ".join(f"{col[1]} ({col[2]})" for col in columns)
        schema_lines.append(f"{table}: {cols}")
    conn.close()
    return "\n".join(schema_lines)


def _generate_sql(question: str) -> str:
    schema = _schema_description()
    system = (
        "You are an expert SQL analyst. "
        "Given a business question and a SQLite schema, write a single SELECT query. "
        "Rules: only reference listed tables/columns, never modify data, "
        "use snake_case column names exactly as provided, and include ORDER BY / LIMIT "
        "when returning ranked results. Return ONLY the SQL query."
    )
    prompt = f"Schema:\n{schema}\n\nQuestion: {question}\nSQL:"
    sql = complete(prompt, system=system)
    sql = sql.strip().strip("`")
    # Remove markdown fences if present
    if sql.lower().startswith("select"):
        return sql
    if "```" in sql:
        sql = sql.split("```")
        if len(sql) >= 2:
            return sql[1].strip()
    return sql


def _run_sql(sql: str) -> pd.DataFrame:
    ensure_db()
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query(sql, conn)
    finally:
        conn.close()
    return df


def answer_sql_question(question: str, max_rows: int = 100) -> SQLAnswer:
    try:
        sql = _generate_sql(question)
        df = _run_sql(sql)
    except Exception as exc:  # noqa: BLE001
        return SQLAnswer(sql="", dataframe=None, summary="", error=str(exc))

    display_df = df.head(max_rows)
    system = (
        "You are an analytics copilot. Given a SQL result table and the original question, "
        "write 2-3 bullet points summarizing the answer plus one recommended next step. "
        "If the table is empty, explain that no rows matched."
    )
    if display_df.empty:
        table_as_text = "No rows."
    else:
        try:
            table_as_text = display_df.to_markdown(index=False)
        except ImportError:
            # Fallback if tabulate not installed
            table_as_text = display_df.to_string(index=False)
    summary_prompt = (
        f"Question: {question}\n\nSQL result (first {len(display_df)} rows):\n{table_as_text}"
    )
    summary = complete(summary_prompt, system=system)
    return SQLAnswer(sql=sql, dataframe=display_df, summary=summary)
