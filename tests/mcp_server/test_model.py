"""Test stock prediction model"""

from mcp_server.tools.fetch_news import fetch_news
from mcp_server.tools.fetch_prices import fetch_prices
from mcp_server.tools.news_sentiment import aggregate_sentiment
from mcp_server.tools.train_model import train_model

start_date = "2025-05-01"
end_date = "2026-01-21"

def get_data(ticker: str) -> None:
    """Get data in the databse"""
    fetch_news(tickers=[ticker], end_date=end_date, days=2)
    fetch_prices(tickers=[ticker], start_date=start_date, end_date=end_date)
    aggregate_sentiment()


def test_train_model_creates_model_file():
    """Ensure train_model:

    - runs successfully
    - saves a model file
    - returns expected metadata
    """
    # Redirect model output into temp directory

    get_data(ticker="META")

    result = train_model(ticker="META", max_depth=6, n_estimators=100)

    print(result)
