"""Test fetch_prices function"""

import sqlite3
from pathlib import Path

import pandas as pd

from mcp_server.tools.fetch_prices import fetch_prices

DB_PATH = Path(__file__).parent.parent.parent / "data" / "market_news.db"


def test_fetch_prices():
    """Test fetch_prices function"""
    fetch_prices(["META"], "2025-12-17", "2025-12-19")
    conn = sqlite3.connect(DB_PATH)
    result = pd.read_sql("SELECT * FROM prices_daily", conn)
    conn.close()

    print(result.tail())
