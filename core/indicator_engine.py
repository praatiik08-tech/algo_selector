import pandas as pd


def calculate_indicators(df):
    """
    Add RSI + VWAP to dataframe
    MUST return DataFrame (NOT dict)
    """

    df = df.copy()

    # ---- RSI ----
    delta = df["close"].diff()

    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()

    rs = gain / loss
    df["rsi"] = 100 - (100 / (1 + rs))

    # ---- VWAP ----
    df["vwap"] = (df["close"] * df["volume"]).cumsum() / df["volume"].cumsum()

    return df