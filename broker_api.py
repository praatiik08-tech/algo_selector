import requests
import pandas as pd
from config.settings import ACCESS_TOKEN, INSTRUMENT_FILE

# Load instrument file
instrument_df = pd.read_csv(INSTRUMENT_FILE)

# Create mappings
symbol_to_key = dict(zip(instrument_df["trading_symbol"], instrument_df["instrument_key"]))
key_to_symbol = dict(zip(instrument_df["instrument_key"], instrument_df["trading_symbol"]))


def get_ltp_batch(symbols):
    try:
        # Convert symbols to instrument keys
        keys = []
        for symbol in symbols:
            if symbol in symbol_to_key:
                keys.append(symbol_to_key[symbol])
            else:
                print(f"Symbol not found: {symbol}")

        if not keys:
            return {}

        key_string = ",".join(keys)

        url = "https://api.upstox.com/v3/market-quote/ltp"

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {ACCESS_TOKEN}"
        }

        params = {
            "instrument_key": key_string
        }

        response = requests.get(url, headers=headers, params=params)
        data = response.json()

        if data["status"] != "success":
            print("API ERROR:", data)
            return {}

        prices = {}

        # IMPORTANT: Use instrument_token from response
        for item in data["data"].values():
            instrument_key = item["instrument_token"]  # NSE_EQ|INE002A01018
            last_price = item["last_price"]

            if instrument_key in key_to_symbol:
                symbol = key_to_symbol[instrument_key]
                prices[symbol] = last_price

        return prices

    except Exception as e:
        print("Error fetching LTP batch:", e)
        return {}