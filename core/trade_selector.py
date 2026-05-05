import pandas as pd

def select_top_trades(df):
    if df is None or len(df) == 0:
        print("No trades found today.")
        return pd.DataFrame()

    df = df.sort_values(by="score", ascending=False)
    top_trades = df.head(5)

    return top_trades