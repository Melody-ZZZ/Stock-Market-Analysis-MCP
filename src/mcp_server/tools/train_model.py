"""Train stock prediction model"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split

from mcp_server.schemas import TrainModelResult

MODEL_PATH = Path(__file__).parent.parent.parent.parent / "models"
DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "market_news.db"
threshold = 0.005

def train_model(
    ticker: str, n_estimators: int = 100, max_depth: int = 8
) -> TrainModelResult:
    """Train a price prediction model using sentiment + price history."""
    conn = sqlite3.connect(DB_PATH)
    sql = """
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
        ORDER BY s.ticker, s.date;
    """

    df = pd.read_sql(sql, conn)  # noqa: PD901
    conn.close()

    if df.empty:
        return TrainModelResult(
            status="failed: no data",
            n_samples=0,
            features=[],
            params={},
            ins_rmse=0.0,
            oos_rmse=0.0,
        )

    # Convert columns
    df["avg_sentiment"] = pd.to_numeric(df["avg_sentiment"], errors="coerce")
    df["daily_return"] = pd.to_numeric(df["daily_return"], errors="coerce")
    df["close"] = pd.to_numeric(df["close"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"])

    # Sort to ensure sequential lag features
    df = df.sort_values(["ticker", "date"]).reset_index(drop=True)  # noqa: PD901

    # --- Feature engineering ---
    df["return_lag1"] = df.groupby("ticker")["daily_return"].shift(1)
    df["return_lag2"] = df.groupby("ticker")["daily_return"].shift(2)
    df["price_change"] = df.groupby("ticker")["close"].pct_change()

    df["sentiment_3d"] = (
        df.groupby("ticker")["avg_sentiment"]
        .rolling(3)
        .mean()
        .reset_index(level=0, drop=True)
    )
    df["return_7d"] = (
        df.groupby("ticker")["daily_return"]
        .rolling(7)
        .mean()
        .reset_index(level=0, drop=True)
    )

    # Target: next-day return
    df["next_day_return"] = df.groupby("ticker")["daily_return"].shift(-1)
    df["target"] = (df["next_day_return"] > threshold).astype(int)

    # Drop rows with NaNs due to lags
    df = df.dropna()  # noqa: PD901

    if df.empty:
        return TrainModelResult(
            status="failed: insufficient data after feature engineering",
            n_samples=0,
            features=[],
            params={},
            ins_rmse=0.0,
            oos_rmse=0.0,
        )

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

    X = df[feature_cols]
    y = df["next_day_return"]
    t = df["target"]

    # Train-test split
    X_train, X_test, y_train, y_test, t_train, t_test = train_test_split(
        X, y, t, test_size=0.2, shuffle=False, random_state=42
    )

    # Model
    model = RandomForestRegressor(n_estimators=n_estimators, max_depth=max_depth)
    model_c = RandomForestClassifier(n_estimators=n_estimators, max_depth=max_depth, class_weight={0: 1, 1: 5})

    model.fit(X_train, y_train)
    model_c.fit(X_train, t_train)

    # Evaluate Model Performance
    y_ins = model.predict(X_train)
    y_oos = model.predict(X_test)
    t_ins = model_c.predict(X_train)
    t_oos = model_c.predict(X_test)

    ins_rmse = np.sqrt(mean_squared_error(y_train, y_ins))
    oos_rmse = np.sqrt(mean_squared_error(y_test, y_oos))
    ins_acc = np.sum(t_ins==t_train)/len(t_train)
    oos_acc = np.sum(t_oos==t_test)/len(t_test)

    # Train with full data
    model.fit(X, y)
    model_c.fit(X, t)

    # Save model
    Path.mkdir(Path(MODEL_PATH), exist_ok=True)
    joblib.dump(model, f"{MODEL_PATH}/{ticker}_model.pkl")
    joblib.dump(model_c, f"{MODEL_PATH}/{ticker}_model_c.pkl")

    return TrainModelResult(
        status="success",
        n_samples=len(df),
        features=feature_cols,
        params={"n_estimators": n_estimators, "max_depth": max_depth},
        ins_rmse=ins_rmse,
        oos_rmse=oos_rmse,
        ins_acc=ins_acc,
        oos_acc=oos_acc
    )
