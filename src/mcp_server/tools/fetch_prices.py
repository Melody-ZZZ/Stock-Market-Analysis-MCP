"""Fetch daily prices and calculate returns for each ticker"""

import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd
import yfinance as yf

from mcp_server.schemas import Prices, TickerPrice

DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "market_news.db"


def init_prices_db(db_path: str = DB_PATH) -> None:
    """Create prices table in the database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prices_daily (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker TEXT NOT NULL,
        date DATE NOT NULL,
        open REAL,
        high REAL,
        low REAL,
        close REAL,
        volume INTEGER,
        daily_return REAL,
        updated_at TIMESTAMP,
        UNIQUE(ticker, date)
    )
    """)
    conn.commit()
    conn.close()


def fetch_prices(
    tickers: list[str], start_date: str, end_date: str, db_path: str = DB_PATH
) -> Prices:
    """Fetch historical prices for tickers and store daily returns."""
    init_prices_db()
    conn = sqlite3.connect(db_path)
    updated_at = datetime.utcnow().isoformat()

    for ticker in tickers:
        df = yf.download(ticker, start=start_date, end=end_date, progress=False)  # noqa: PD901
        if df.empty:
            print(f"No price data for {ticker}.")
            continue

        df = df.stack(level=1).reset_index()  # noqa: PD013, PD901
        df["Ticker"] = ticker.upper()
        df["Date"] = pd.to_datetime(df["Date"]).dt.date
        # Calculate daily return
        df["Daily_Return"] = df["Close"].pct_change()
        df["Updated_At"] = updated_at

        # Select relevant columns
        store_df = df.rename(
            columns={
                "Ticker": "ticker",
                "Date": "date",
                "Open": "open",
                "High": "high",
                "Low": "low",
                "Close": "close",
                "Volume": "volume",
                "Daily_Return": "daily_return",
                "Updated_At": "updated_at",
            }
        )[
            [
                "ticker",
                "date",
                "open",
                "high",
                "low",
                "close",
                "volume",
                "daily_return",
                "updated_at",
            ]
        ]

        prices = Prices(news=[])
        # Insert into DB
        for _, row in store_df.iterrows():
            conn.execute(
                """
            INSERT OR REPLACE INTO prices_daily
            (ticker, date, open, high, low, close, volume, daily_return, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    row["ticker"],
                    row["date"],
                    row["open"],
                    row["high"],
                    row["low"],
                    row["close"],
                    row["volume"],
                    row["daily_return"],
                    row["updated_at"],
                ),
            )
            prices.news.append(
                TickerPrice(
                    ticker=row["ticker"],
                    date=row["date"],
                    open=row["open"],
                    high=row["high"],
                    low=row["low"],
                    close=row["close"],
                    volume=row["volume"],
                    daily_return=row["daily_return"],
                    updated_at=row["updated_at"],
                )
            )
        conn.commit()
        print(f"Stored {len(store_df)} rows for {ticker}.")

    conn.close()

    return prices
