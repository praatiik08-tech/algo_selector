import pandas as pd

from core.data_fetcher import fetch_stock_data
from core.indicator_engine import calculate_indicators
from core.zone_detector import detect_zones
from core.probabilistic_model import score_stock


def scan_market():
    stocks = pd.read_csv("data/nifty100_instruments.csv")

    results = []

    for _, row in stocks.iterrows():
        symbol = row["trading_symbol"]
        instrument_key = row["instrument_key"]

        try:
            print(f"Processing {symbol}")

            df = fetch_stock_data(instrument_key)

            if df is None or not isinstance(df, pd.DataFrame) or df.empty:
                continue

            df = calculate_indicators(df)
            df = detect_zones(df)

            df["symbol"] = symbol

            trade = score_stock(df)

            if trade:
                trade["instrument_key"] = instrument_key
                results.append(trade)

        except Exception as e:
            print(f"Error processing {symbol}")
            continue

    if len(results) == 0:
        return pd.DataFrame()

    return pd.DataFrame(results)