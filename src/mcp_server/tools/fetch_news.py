"""Fetches financial news for given tickers from MarketAux API.

Returns a MarketNews item that contains a list of MarketNewsArticle with standardized fields.
"""

from __future__ import annotations

import logging
import os
import time
from datetime import UTC, datetime, timedelta

import pandas as pd
import requests
from dotenv import load_dotenv

from mcp_server.schemas import MarketNews, MarketNewsArticle
from mcp_server.scripts.store_news import store_news

load_dotenv()
NEWS_ENDPOINT = "https://api.marketaux.com/v1/news/all"
NEWS_KEY = os.getenv("NEWS_API_KEY")
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def fetch_news(
    tickers: list[str], end_date: str, days: int = 1, delay: float = 0.5
) -> MarketNews:
    """Fetch market news for a list of tickers in the specified time range.

    Args:
        tickers : list of str
            e.g. ["AAPL", "NVDA"]
        end_date : str
            The end date for the intended time period
        days : int, default 1
            How many days back to fetch.
        delay : float, default 0.5
            Seconds to wait between API calls (politeness delay).

    Returns:
        MarketNews
            Columns: ticker, source, title, link, published, fetched_at
    """
    if len(tickers) * days > 100:  # noqa: PLR2004
        raise ValueError("Too many API requests will be made")
    if not NEWS_KEY:
        raise ValueError("Missing NEWS_API_KEY")

    now = datetime.now(UTC)
    fetched_at = now.isoformat()

    all_rows = []
    for i in range(days):
        day_date = (
            (datetime.strptime(end_date, "%Y-%m-%d") - timedelta(days=i + 1))
            .date()
            .isoformat()
        )
        for ticker in tickers:
            params = {
                "api_token": NEWS_KEY,
                "symbols": ticker.upper(),
                "published_on": day_date,
                "filter_entities": "true",
                "language": "en",
            }
            try:
                r = requests.get(NEWS_ENDPOINT, params=params, timeout=15)
                r.raise_for_status()
                resp = r.json()
                data = resp.get("data", [])
                for item in data:
                    pub_raw = item.get("published_at")
                    if pub_raw:
                        pub_time = datetime.fromisoformat(
                            pub_raw.replace("Z", "+00:00")
                        )
                    else:
                        pub_time = None
                    all_rows.append(
                        {
                            "ticker": ticker.upper(),
                            "source": item.get("source"),
                            "title": item.get("title", "").strip(),
                            "summary": item.get("description"),
                            "link": item.get("url"),
                            "published": pub_time,
                            "fetched_at": fetched_at,
                            "sentiment": item.get("entities")[0]["sentiment_score"],
                        }
                    )
            except Exception as e:
                raise RuntimeError("Cannot reach api endpoint.") from e
            time.sleep(delay)

    df = pd.DataFrame(all_rows)  # noqa: PD901
    if df.empty:
        logger.info("No news found for given parameters.")
        return MarketNews(news=[])

    df.drop_duplicates(subset=["title"])
    df.sort_values(["ticker", "published"], ascending=[True, False])
    df.reset_index(drop=True)

    store_news(df, clear_db=False)
    news = MarketNews(news=[MarketNewsArticle(**row) for row in all_rows])

    return news
