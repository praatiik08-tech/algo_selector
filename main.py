import pandas as pd
import os
from core.data_fetcher import fetch_all_timeframes

INSTRUMENT_FILE = "data/nifty100_instruments.csv"
DATA_FOLDER = "data/historical_data"

def main():
    df = pd.read_csv(INSTRUMENT_FILE)
    os.makedirs(DATA_FOLDER, exist_ok=True)

    for index, row in df.iterrows():
        symbol = row['trading_symbol']
        instrument_key = row['instrument_key']

        print(f"\nProcessing {symbol}")

        data = fetch_all_timeframes(instrument_key)

        if data is None:
            continue

        for tf in data:
            file_path = f"{DATA_FOLDER}/{symbol}_{tf}.csv"
            data[tf].to_csv(file_path, index=False)

if __name__ == "__main__":
    main()