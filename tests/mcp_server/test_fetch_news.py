"""Test fetch_news tool"""

from mcp_server.tools.fetch_news import fetch_news


def test_fetch_market_news():
    """Test fetch_market_news tool"""
    sample = fetch_news(["META"], end_date="2025-12-05", days=40)
    print(sample)
