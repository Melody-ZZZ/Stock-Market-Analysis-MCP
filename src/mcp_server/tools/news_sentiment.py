"""Aggregate news sentiment score for each ticker"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

import pandas as pd

from mcp_server.schemas import NewsSentiment, Sentiment

DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "market_news.db"


def init_sentiment_db(db_path: str = DB_PATH) -> None:
    """Create sentiment table in the database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sentiment_daily (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker TEXT NOT NULL,
        date DATE NOT NULL,
        avg_sentiment REAL,
        article_count INTEGER,
        updated_at TIMESTAMP,
        UNIQUE(ticker, date)
    )
    """)
    conn.commit()
    conn.close()


def aggregate_sentiment(
    start_date: Optional[str] = None,  # noqa: UP007
    end_date: Optional[str] = None,  # noqa: UP007
    db_path: str = DB_PATH,
) -> Sentiment:
    """Aggregate sentiment scores for given tickers/day across date range.

    Args:
        start_date : str, optional
            'YYYY-MM-DD' inclusive. Defaults to None (all dates)
        end_date : str, optional
            'YYYY-MM-DD' inclusive. Defaults to None (all dates)
        db_path : str
            Path to SQLite database

    Returns:
        Sentiment
            Columns: ticker, date (if daily), avg_sentiment, article_count
    """
    init_sentiment_db()
    conn = sqlite3.connect(db_path)

    query = """
    SELECT ticker, published, sentiment
    FROM news_articles
    WHERE sentiment IS NOT NULL
    """

    if start_date:
        query += f" AND published >= '{start_date}'"
    if end_date:
        query += f" AND published <= '{end_date}'"

    df = pd.read_sql(query, conn)  # noqa: PD901

    if df.empty:
        conn.close()
        print("No valid sentiment data to aggregate.")
        return pd.DataFrame()  # no data

    agg = (
        df.groupby(["ticker", "published"])
        .agg(avg_sentiment=("sentiment", "mean"), article_count=("sentiment", "count"))
        .reset_index()
        .rename(columns={"published": "date"})
    )
    agg["updated_at"] = datetime.utcnow().isoformat()

    sentiment = Sentiment(news=[])

    for _, row in agg.iterrows():
        conn.execute(
            """
        INSERT OR REPLACE INTO sentiment_daily
        (ticker, date, avg_sentiment, article_count, updated_at)
        VALUES (?, ?, ?, ?, ?)
        """,
            (
                row["ticker"],
                row["date"],
                row["avg_sentiment"],
                row["article_count"],
                row["updated_at"],
            ),
        )

        sentiment.news.append(
            NewsSentiment(
                ticker=row["ticker"],
                date=row["date"],
                avg_sentiment=row["avg_sentiment"],
                article_count=row["article_count"],
                updated_at=row["updated_at"],
            )
        )

    conn.commit()
    conn.close()

    return sentiment
