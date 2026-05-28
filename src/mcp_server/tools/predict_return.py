"""Predict next-day stock return & price using the trained model."""

from __future__ import annotations

import logging
import sqlite3
from datetime import datetime
from pathlib import Path

import joblib
import pandas as pd

from mcp_server.schemas import PredictionOutput

logger = logging.getLogger(__name__)


MODEL_PATH = Path(__file__).parent.parent.parent.parent / "models"
DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "market_news.db"


def _load_latest_merged_data(ticker: str) -> pd.DataFrame:
    """Loads sentiment + price table from DB for a single ticker.

    Returns a recent dataframe sorted by date.
    """
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT
            s.ticker,
            s.date,
            s.avg_sentiment,
            s.article_count,
            p.close,
            p.daily_return
        FROM sentiment_daily s
        JOIN prices_daily p
            ON s.ticker = p.ticker
           AND s.date   = p.date
        ORDER BY s.date ASC
    """
    df = pd.read_sql_query(query, conn)  # noqa: PD901
    conn.close()

    if df.empty:
        raise ValueError(f"No data found for ticker {ticker}")

    df["date"] = pd.to_datetime(df["date"])
    return df


def _compute_features(df: pd.DataFrame) -> pd.DataFrame:
    """Recompute the feature engineering exactly like in train_model().

    Returns the last available row with features.
    """
    df = df.copy()  # noqa: PD901

    # Feature calculations
    df["sentiment_3d"] = (
        df.groupby("ticker")["avg_sentiment"]
        .rolling(3)
        .mean()
        .reset_index(level=0, drop=True)
    )
    df["return_lag1"] = df.groupby("ticker")["daily_return"].shift(1)
    df["return_lag2"] = df.groupby("ticker")["daily_return"].shift(2)
    df["return_7d"] = (
        df.groupby("ticker")["daily_return"]
        .rolling(7)
        .mean()
        .reset_index(level=0, drop=True)
    )
    df["price_change"] = df["close"].pct_change()

    # LAST row is what we will predict from
    last = df.iloc[-1:]

    # Choose exactly SAME features used during training
    feature_cols = [
        "avg_sentiment",
        "sentiment_3d",
        "daily_return",
        "return_lag1",
        "return_lag2",
        "price_change",
        "return_7d",
        "article_count",
    ]

    X = last[feature_cols]

    if X.isna().any().any():
        logger.warning(
            "Feature row contains NaN. The model may not predict accurately."
        )

    return last, X


def predict_price(ticker: str) -> PredictionOutput:
    """Predict next-day return & next-day price for a ticker.

    Returns a PricePredictionOutput schema object
    containing ticker, predicted return, and predicted price.
    """
    ticker = ticker.upper()

    try:
        model = joblib.load(f"{MODEL_PATH}/{ticker}_model.pkl")
        model_c = joblib.load(f"{MODEL_PATH}/{ticker}_model_c.pkl")
    except Exception as e:
        raise RuntimeError("Model not trained yet. Run train_model first.") from e

    # Load merged data
    df = _load_latest_merged_data(ticker)  # noqa: PD901

    # Extract features
    last_row, X = _compute_features(df)

    # Perform prediction
    pred_return = float(model.predict(X)[0])
    signal = float(model_c.predict(X)[0])

    # Compute predicted next-day price
    last_close = float(last_row["close"].iloc[0])
    next_price = last_close * (1 + pred_return)

    prediction_obj = PredictionOutput(
        ticker=ticker,
        last_close=last_close,
        predicted_return=pred_return,
        predicted_price=next_price,
        signal=signal,
        prediction_time=datetime.utcnow().isoformat(),
    )

    return prediction_obj
