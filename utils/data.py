import yfinance as yf
import pandas as pd
import numpy as np


def fetch_stock_data(ticker: str, period: str = "6mo", interval: str = "1d"):
    """
    Fetch OHLCV data for a given ticker.
    period options: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y
    interval options: 1m, 5m, 15m, 1h, 1d, 1wk
    """
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period, interval=interval)
        if df.empty:
            return None, "Ticker not found or no data available."
        df.index = pd.to_datetime(df.index)
        df.index = df.index.tz_localize(None)  # remove timezone for cleaner display
        return df, None
    except Exception as e:
        return None, str(e)


def fetch_stock_info(ticker: str):
    """Fetch company metadata and key metrics."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return info, None
    except Exception as e:
        return {}, str(e)


def compute_moving_averages(df: pd.DataFrame, windows: list = [7, 21, 50]):
    """Add moving average columns to the dataframe."""
    for w in windows:
        if len(df) >= w:
            df[f"MA{w}"] = df["Close"].rolling(window=w).mean()
    return df


def compute_risk_metrics(df: pd.DataFrame, risk_free_rate: float = 0.05):
    """
    Compute daily returns, annualised volatility, and Sharpe ratio.
    risk_free_rate: annual rate (default 5% — reasonable for Nigeria/emerging markets)
    """
    df = df.copy()
    df["Daily_Return"] = df["Close"].pct_change()

    # Annualised volatility
    volatility = df["Daily_Return"].std() * np.sqrt(252)

    # Sharpe ratio
    avg_daily_return = df["Daily_Return"].mean()
    daily_rf = risk_free_rate / 252
    sharpe = ((avg_daily_return - daily_rf) / df["Daily_Return"].std()) * np.sqrt(252)

    # Max drawdown
    roll_max = df["Close"].cummax()
    drawdown = (df["Close"] - roll_max) / roll_max
    max_drawdown = drawdown.min()

    return {
        "volatility": round(volatility * 100, 2),       # as %
        "sharpe_ratio": round(sharpe, 2),
        "max_drawdown": round(max_drawdown * 100, 2),   # as %
        "total_return": round(
            ((df["Close"].iloc[-1] - df["Close"].iloc[0]) / df["Close"].iloc[0]) * 100, 2
        ),
    }


def build_portfolio_summary(tickers: list, weights: list, period: str = "6mo"):
    """
    Build a portfolio performance summary given tickers and weights.
    weights should sum to 1.0
    """
    closes = {}
    for t in tickers:
        df, err = fetch_stock_data(t, period=period)
        if df is not None:
            closes[t] = df["Close"]

    if not closes:
        return None, "No valid tickers found."

    price_df = pd.DataFrame(closes).dropna()

    # Normalised to 100 at start
    norm = price_df / price_df.iloc[0] * 100

    # Weighted portfolio value
    w = np.array(weights[:len(price_df.columns)])
    w = w / w.sum()  # re-normalise in case of mismatch
    portfolio_value = (norm * w).sum(axis=1)

    return price_df, portfolio_value, None
