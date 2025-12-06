"""Identify which tickers are outperforming or underperforming SPY, and how this relates to sentiment trends"""

import sqlite3
from pathlib import Path
from typing import Optional

import pandas as pd

from mcp_server.schemas import PerformanceAnalytics, StockAnalytics
from mcp_server.tools.sentiment_price import merge_sentiment_price

DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "market_news.db"


def analyze_outperformance(
    start_date: Optional[str] = None,  # noqa: UP007
    end_date: Optional[str] = None,  # noqa: UP007
    db_path: str = DB_PATH,
) -> PerformanceAnalytics:
    """Compare each ticker’s sentiment and abnormal return vs SPY over a given period.

    Args:
        start_date: str (optional) - inclusive start date (YYYY-MM-DD)
        end_date: str (optional) - inclusive end date (YYYY-MM-DD)
        db_path: str - path to the database

    Returns:
        PerformanceAnalytics
            Columns: avg_sentiment, avg_abnormal_return, sentiment_trend, performance_flag
    """
    # Merge sentiment with price and store in db
    try:
        merge_sentiment_price()
    except Exception:
        print("Sentiment_price_daily table is empty. Run aggregate_sentiment() first.")

    conn = sqlite3.connect(db_path)

    # Load merged dataset
    query = "SELECT * FROM sentiment_price_daily"
    df = pd.read_sql(query, conn)  # noqa: PD901
    conn.close()

    if df.empty:
        print("Sentiment_price_daily table is empty. Run fetch_news() first.")
        return PerformanceAnalytics(news=[])

    # Convert date to datetime
    df["date"] = pd.to_datetime(df["date"])

    # Filter by period
    if start_date:
        df = df[df["date"] >= pd.to_datetime(start_date)]  # noqa: PD901
    if end_date:
        df = df[df["date"] <= pd.to_datetime(end_date)]  # noqa: PD901

    if df.empty:
        print("No data found for the given date range.")
        return PerformanceAnalytics(news=[])

    # Group by ticker
    agg = df.groupby("ticker").agg(
        {
            "avg_sentiment": "mean",
            "abnormal_return": "mean",
            "rolling_sentiment": ["first", "last"],
        }
    )

    # Flatten multi-index columns
    agg.columns = [
        "avg_sentiment",
        "avg_abnormal_return",
        "sentiment_start",
        "sentiment_end",
    ]
    agg = agg.reset_index()

    # Sentiment trend direction
    agg["sentiment_trend"] = (agg["sentiment_end"] - agg["sentiment_start"]).apply(
        lambda x: "rising" if x > 0.01 else "falling" if x < -0.01 else "flat"  # noqa: PLR2004
    )

    # Performance classification
    agg["performance_flag"] = agg["avg_abnormal_return"].apply(
        lambda x: "outperformed" if x > 0.0 else "underperformed"
    )

    # Unexpected signals
    def classify_combined(row: object) -> str:
        if (
            row["sentiment_trend"] == "rising"
            and row["performance_flag"] == "underperformed"
        ):
            return "Divergence_negative"
        if (
            row["sentiment_trend"] == "falling"
            and row["performance_flag"] == "outperformed"
        ):
            return "Divergence_positive"
        else:
            return "aligned"

    agg["signal"] = agg.apply(classify_combined, axis=1)

    # Sort by abnormal return
    agg = agg.sort_values("avg_abnormal_return", ascending=False)

    print("✅ Analysis complete.")

    records = agg.to_dict(orient="records")
    performance = PerformanceAnalytics(news=[StockAnalytics(**row) for row in records])

    return performance
