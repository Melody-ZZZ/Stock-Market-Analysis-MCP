"""Store news dataframe as database"""

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "market_news.db"


def init_db(db_path: str = DB_PATH, clear_db: bool = True) -> None:
    """Initialize the SQLite database and news_articles table."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Clear DB
    if clear_db:
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name NOT LIKE 'sqlite_%';
        """)

        tables = cursor.fetchall()

        for (table,) in tables:
            cursor.execute(f"DROP TABLE IF EXISTS {table};")

        conn.commit()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS news_articles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker TEXT NOT NULL,
        source TEXT,
        title TEXT NOT NULL,
        summary TEXT,
        link TEXT,
        published DATE,
        fetched_at TIMESTAMP,
        sentiment REAL,
        UNIQUE(ticker, title)
    )
    """)
    conn.commit()
    conn.close()


def store_news(df: pd.DataFrame, db_path: str = DB_PATH, clear_db: bool = True) -> None:
    """Store a DataFrame of news articles into SQLite database.

    Args:
        df : pd.DataFrame
        Must contain columns: ['ticker','source','title','summary','link','published','fetched_at','sentiment']
        db_path : str
        clear_db : bool
        Whether to clear the db or not before storing new data
        Path to SQLite database.
    """
    if df.empty:
        print("No news to store.")
        return

    # Ensure only the expected columns
    expected_cols = [
        "ticker",
        "source",
        "title",
        "summary",
        "link",
        "published",
        "fetched_at",
        "sentiment",
    ]
    df = df[expected_cols].copy()  # noqa: PD901

    # Ensure published is YYYY-MM-DD
    df["published"] = pd.to_datetime(df["published"]).dt.date

    # Handle NaN sentiment as NULL
    df["sentiment"] = df["sentiment"].where(pd.notna(df["sentiment"]), None)

    # Connect to DB
    init_db(db_path=db_path, clear_db=clear_db)
    conn = sqlite3.connect(db_path)

    try:
        # Insert while ignoring duplicates (ticker+title unique)
        for _, row in df.iterrows():
            conn.execute(
                """
            INSERT OR IGNORE INTO news_articles
            (ticker, source, title, summary, link, published, fetched_at, sentiment)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    row["ticker"],
                    row["source"],
                    row["title"],
                    row["summary"],
                    row["link"],
                    row["published"],
                    row["fetched_at"],
                    row["sentiment"],
                ),
            )
        conn.commit()
        print(f"Inserted {conn.total_changes} new articles.")
    finally:
        conn.close()
