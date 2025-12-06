"""Merge Sentiment and Price data and store in the database"""

import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "market_news.db"


def init_sentiment_price_db(db_path: str = DB_PATH) -> None:
    """Create sentiment+price table in the database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sentiment_price_daily (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker TEXT NOT NULL,
        date DATE NOT NULL,
        avg_sentiment REAL,
        article_count INTEGER,
        daily_return REAL,
        spy_return REAL,
        abnormal_return REAL,
        rolling_sentiment REAL,
        rolling_return REAL,
        updated_at TIMESTAMP,
        UNIQUE(ticker, date)
    )
    """)
    conn.commit()
    conn.close()


# Merge sentiment + price
def merge_sentiment_price(db_path: str = DB_PATH, window: int = 7) -> None:
    """Merge sentiment_daily and prices_daily tables,

    compute abnormal return vs SPY and rolling averages.
    """
    init_sentiment_price_db()
    conn = sqlite3.connect(db_path)
    updated_at = datetime.utcnow().isoformat()

    # Load tables
    sentiment = pd.read_sql(
        "SELECT ticker, date, avg_sentiment, article_count FROM sentiment_daily", conn
    )
    prices = pd.read_sql("SELECT ticker, date, daily_return FROM prices_daily", conn)

    # Convert to datetime for merging
    sentiment["date"] = pd.to_datetime(sentiment["date"])
    prices["date"] = pd.to_datetime(prices["date"])

    # Extract SPY benchmark
    spy = prices[prices["ticker"] == "SPY"][["date", "daily_return"]].rename(
        columns={"daily_return": "spy_return"}
    )

    # Merge sentiment + price + spy
    merged = sentiment.merge(prices, on=["ticker", "date"], how="left")
    merged = merged.merge(spy, on="date", how="left")

    # Compute abnormal return
    merged["abnormal_return"] = merged["daily_return"] - merged["spy_return"]

    # Rolling metrics per ticker
    merged = merged.sort_values(["ticker", "date"])
    merged["rolling_sentiment"] = merged.groupby("ticker")["avg_sentiment"].transform(
        lambda x: x.rolling(window, min_periods=1).mean()
    )
    merged["rolling_return"] = merged.groupby("ticker")["daily_return"].transform(
        lambda x: x.rolling(window, min_periods=1).mean()
    )

    merged["updated_at"] = updated_at

    # Select final columns
    merged = merged[
        [
            "ticker",
            "date",
            "avg_sentiment",
            "article_count",
            "daily_return",
            "spy_return",
            "abnormal_return",
            "rolling_sentiment",
            "rolling_return",
            "updated_at",
        ]
    ]

    # Write to DB
    merged.to_sql("sentiment_price_daily", conn, if_exists="replace", index=False)
    conn.commit()
    conn.close()

    print(f"Merged {len(merged)} rows into sentiment_price_daily.")
