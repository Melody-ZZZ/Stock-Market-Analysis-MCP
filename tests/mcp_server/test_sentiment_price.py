"""Test merge_sentiment_prices function"""

import sqlite3
from pathlib import Path

import pandas as pd

from mcp_server.tools.sentiment_price import merge_sentiment_price

DB_PATH = Path(__file__).parent.parent.parent / "data" / "market_news.db"


def test_fetch_prices():
    """Test merge_sentiment_prices function"""
    merge_sentiment_price()
    conn = sqlite3.connect(DB_PATH)
    result = pd.read_sql("SELECT * FROM sentiment_price_daily", conn)
    conn.close()

    print(result.head())
