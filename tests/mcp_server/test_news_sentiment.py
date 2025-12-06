"""Test aggregate_sentiment tool"""

from mcp_server.tools.news_sentiment import aggregate_sentiment


def test_news_sentiment():
    """Test aggregate_sentiment tool"""
    agg_daily = aggregate_sentiment()
    print(agg_daily)
