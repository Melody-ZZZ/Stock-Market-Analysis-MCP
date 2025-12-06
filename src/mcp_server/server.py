"""Main MCP server application.

This server exposes two tools for text analysis and document search.
"""

from pathlib import Path

from fastmcp import FastMCP

from mcp_server.config.settings import config
from mcp_server.schemas import (
    AnswerWithCitations,
    MarketNews,
    PerformanceAnalytics,
    PredictionOutput,
    Prices,
    Sentiment,
    TextProfile,
    TrainModelResult,
)
from mcp_server.tools.corpus_answer import corpus_answer
from mcp_server.tools.fetch_news import fetch_news
from mcp_server.tools.fetch_prices import fetch_prices
from mcp_server.tools.news_sentiment import aggregate_sentiment
from mcp_server.tools.performance_analytics import analyze_outperformance
from mcp_server.tools.predict_return import predict_price
from mcp_server.tools.text_profile import text_profile
from mcp_server.tools.train_model import train_model
from mcp_server.tools.vector_search import search_news

# Initialize the MCP server
mcp = FastMCP(name=config.app_name, instructions=config.app_instructions)

DB_PATH = Path(__file__).parent.parent.parent / "data" / "market_news.db"


@mcp.tool
def corpus_answer_tool(query: str) -> AnswerWithCitations:
    """Answer a question using the local corpus with citations.

    Args:
        query: The question or search query

    Returns:
        AnswerWithCitations: Answer with supporting source documents
    """
    return corpus_answer(query)


@mcp.tool
def text_profile_tool(text_or_doc_id: str) -> TextProfile:
    """Compute text analytics for a document or raw text.

    Args:
        text_or_doc_id: Either a document ID (filename) or raw text to analyze

    Returns:
        TextProfile: Complete text analytics profile including readability,
                     sentiment, keywords, and linguistic features
    """
    return text_profile(text_or_doc_id)


@mcp.tool
def fetch_market_news(tickers: list[str], end_date: str, num_days: int) -> MarketNews:
    """Fetch financial market news for the tickers mentioned for the past num_days, excluding the end date.

    Fetch prices fot the tickers mentioned from the past num_days and store them in the database.

    Args:
        tickers: a list of tickers
        end_date: the end date for the intended time period
        num_days: number of days to look back into

        Please make sure len(tickers) * num_days is less than 100

    Returns:
        MarketNews: a list of market news documentation including title, url, summary, publish date,
        source, and sentiment score
    """
    return fetch_news(tickers=tickers, end_date=end_date, days=num_days)


@mcp.tool
def fetch_market_prices(
    tickers: list[str], start_date: str | None, end_date: str | None
) -> Prices:
    """Fetch prices for the tickers mentioned for the past num_days.

    Fetch prices fot the tickers mentioned between start_date and end_date
    and store them in the database.

    Args:
        tickers: a list of tickers
        start_date: The start date of the specified time period
        end_date: The end date of the specified time period

    Returns:
        Prices: a list of price documentation including open, high, low, close,
        trading volume, and total return
    """
    return fetch_prices(tickers=tickers, start_date=start_date, end_date=end_date)


@mcp.tool
def search_market_news(query: str, top_k: int = 5) -> str:
    """Search market news for relevant information.

    This isn't really needed if looking for news by ticker, but could be used to search by events.

    Args:
        query: Research query to search for
        top_k: Number of top results to return

    Returns:
        Formatted string with relevant news excerpts
    """
    return search_news(query, top_k)


@mcp.tool
def aggregate_sentiment_score(
    start_date: str | None = None, end_date: str | None = None
) -> Sentiment:
    """Aggregate daily sentiment scores for each ticker at given date range.

    Args:
        start_date: The start date of the specified time period
        end_date: The end date of the specified time period

    Returns:
        Sentiment: Market news sentiment documentation for each ticker
        including daily average sentiment score and news article count

    """
    return aggregate_sentiment(start_date=start_date, end_date=end_date)


@mcp.tool
def analyze_stock_performance(
    start_date: str | None = None, end_date: str | None = None
) -> PerformanceAnalytics:
    """Analyze each ticker's aggregate sentiment and returns with respect to SPY

    Use this tool after fetch_market_news, fetch_market_prices,
    and aggregate_sentiment_score are used. Otherwise, it would not work.

    Returns:
        PerformanceAnalytics: Stock performance documentaion for each ticker
        including mean sentiment score, ticker return, and its performance compared to the index
    """
    return analyze_outperformance(start_date=start_date, end_date=end_date)


@mcp.tool
def train_prediction_model(
    ticker: str, n_estimators: int = 300, max_depth: int = 8
) -> TrainModelResult:
    """Train Random Forest Prediction Model with the specified parameters

    You may use this tool multiple times to find the best parameters based on the RMSE scores
    The last model you used will be stored, so make sure you train the last model with the best parameters

    Use this tool after fetch_market_news, fetch_market_prices,
    and aggregate_sentiment_score are used for the specified ticker. Otherwise, it would not work.

    Returns:
        TrainModelResult: Stock prediction model training documentaion for a ticker
        including training status, number of days/samples used, features used, paramerters used,
        in-sample RMSE score, out-of-sample RMSE score
        (you can use both scores to see whether the model is over-fitting or not)
    """
    return train_model(ticker=ticker, n_estimators=n_estimators, max_depth=max_depth)


@mcp.tool
def predict_stock_return(ticker: str) -> PredictionOutput:
    """Predict the given ticker's next-day return and price using the best model you found

    Use this tool after fetch_market_news, fetch_market_prices, aggregate_sentiment_score,
    and train_prediction_model are used for the specified ticker. Otherwise, it would not work.

    Returns:
        PredictionOutput: Stock Predcition documentation for a ticker
        including last close price, predicted return, predicted price, and prediction time
    """
    return predict_price(ticker=ticker)


if __name__ == "__main__":
    # Run the server
    # For testing with MCP Inspector, use stdio transport (default)
    # For production deployment, you can use: transport="http"
    import sys

    if "--http" in sys.argv:
        # HTTP transport for production
        mcp.run(transport="http", host=config.host, port=config.port)
    else:
        # STDIO transport for testing with MCP Inspector (default)
        mcp.run(transport="stdio")
