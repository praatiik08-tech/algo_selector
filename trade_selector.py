import pandas as pd


def select_top_trades(df):
    if df is None or len(df) == 0:
        print("No trades found today.")
        return pd.DataFrame()

    # Remove weak trades
    df = df[df["score"] >= 60]

    # Sort by score
    df = df.sort_values(by="score", ascending=False)

    # Remove duplicates / junk
    df = df.drop_duplicates(subset=["symbol"])

    # Take top 5
    top_trades = df.head(5)

    return top_trades