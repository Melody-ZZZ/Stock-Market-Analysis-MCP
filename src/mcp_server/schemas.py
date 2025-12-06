"""Pydantic schemas for MCP server tools.

This module defines the data models for tool inputs and outputs.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class Source(BaseModel):
    """A source document with citation information."""

    doc_id: str = Field(..., description="Document identifier (filename)")
    snippet: str = Field(..., description="Short text excerpt from the document")
    score: float = Field(..., description="Similarity score (0..1)")


class AnswerWithCitations(BaseModel):
    """Answer to a query with supporting sources."""

    answer: str = Field(..., description="Synthesized answer (<=120 words)")
    sources: list[Source] = Field(..., description="1-5 supporting sources")


class TextProfile(BaseModel):
    """Text analytics profile for a document or passage."""

    char_count: int = Field(..., description="Total character count")
    token_count: int = Field(..., description="Total word/token count")
    type_token_ratio: float = Field(..., description="Lexical diversity (unique/total)")
    top_ngrams: list[str] = Field(..., description="Top n-grams from the text")
    readability_flesch: float = Field(..., description="Flesch Reading Ease score")
    sentiment: float = Field(..., description="VADER sentiment score (-1 to 1)")
    keywords: list[str] = Field(..., description="Top keywords/phrases")


class MarketNewsArticle(BaseModel):
    """Market news article documentation for a ticker"""

    ticker: str = Field(
        ...,
        description="The ticker for the main stock/company mentioned in the news article",
    )
    source: str = Field(
        ..., description="Where the news article is published originally"
    )
    title: str = Field(..., description="The title of the news article")
    summary: str = Field(..., description="The summary of the news article")
    link: str = Field(..., description="The url to the original news article")
    published: datetime = Field(..., description="When the news artiled is published")
    fetched_at: datetime = Field(
        ..., description="When the news article is fetched from the API"
    )
    sentiment: float = Field(
        ..., description="News article's sentiment score (-1 to 1)"
    )


class MarketNews(BaseModel):
    """A list of MarketNewArticle items"""

    news: list[MarketNewsArticle] = []


class NewsSentiment(BaseModel):
    """Market news sentiment aggregated by ticker/day"""

    ticker: str = Field(
        ...,
        description="The ticker for the main stock/company mentioned in the news article",
    )
    date: datetime = Field(..., description="The date the news were published")
    avg_sentiment: float = Field(
        ..., description="The average sentiment score of the ticker's news of the day"
    )
    article_count: int = Field(
        ..., description="The total number of news articles aggregated of the day"
    )
    updated_at: datetime = Field(
        ..., description="The time the aggregated score was calculated"
    )


class Sentiment(BaseModel):
    """A list of NewsSentiment items"""

    news: list[NewsSentiment] = []


class TickerPrice(BaseModel):
    """Ticker price information for a given day"""

    ticker: str = Field(
        ...,
        description="The ticker for the main stock/company mentioned in the news article",
    )
    date: datetime = Field(..., description="The date the news were published")
    open: float = Field(
        ..., description="The initial price the stock begins trading for the day"
    )
    high: float = Field(
        ..., description="The highest price the stock reached during the day"
    )
    low: float = Field(
        ..., description="The lowest price the stock reached during the day"
    )
    close: float = Field(
        ..., description="The final price the stock was traded for the day"
    )
    volume: int = Field(
        ..., description="The total trading volume of the stock for the day"
    )
    daily_return: float = Field(..., description="The total return of the day")
    updated_at: datetime = Field(..., description="The time the prices were fetched")


class Prices(BaseModel):
    """A list of TickerPrice items"""

    news: list[TickerPrice] = []


class StockAnalytics(BaseModel):
    """A ticker’s sentiment and abnormal return vs SPY over a given period"""

    ticker: str = Field(
        ...,
        description="The ticker for the main stock/company mentioned in the news article",
    )
    avg_sentiment: float = Field(
        ...,
        description="The average sentiment score of the ticker's news for a given period",
    )
    avg_abnormal_return: float = Field(
        ...,
        description="The difference in return between ticker and SPY for a given period",
    )
    sentiment_start: float = Field(
        ..., description="The ticker's news' sentiment at the start of the given period"
    )
    sentiment_end: float = Field(
        ..., description="The ticker's news' sentiment at the end of the given period"
    )
    sentiment_trend: str = Field(
        ..., description="The ticker's news' sentiment trend over the given period"
    )
    performance_flag: str = Field(
        ..., description="The ticker's performance compared to SPY"
    )
    signal: str = Field(
        ...,
        description="The relationship between the ticker's sentiment and performance over the given period",
    )


class PerformanceAnalytics(BaseModel):
    """A list of StockAnalytics items"""

    news: list[StockAnalytics] = []


class TrainModelResult(BaseModel):
    """Stock prediction model training result"""

    status: str
    n_samples: int
    features: list[str]
    params: dict
    ins_rmse: float
    oos_rmse: float


class PredictionOutput(BaseModel):
    """Stock prediction result"""

    ticker: str
    last_close: float
    predicted_return: float
    predicted_price: float
    prediction_time: str
