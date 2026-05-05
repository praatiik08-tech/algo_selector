import requests
import pandas as pd
from datetime import datetime, timedelta
from config.settings import ACCESS_TOKEN


def fetch_stock_data(instrument_key):
    try:
        to_date = datetime.now().strftime("%Y-%m-%d")
        from_date = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")

        url = f"https://api.upstox.com/v2/historical-candle/{instrument_key}/1minute/{to_date}/{from_date}"

        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {ACCESS_TOKEN}"
        }

        response = requests.get(url, headers=headers, timeout=5)
        data = response.json()

        # ---- VALIDATION ----
        if data.get("status") != "success":
            print("API Error:", data)
            return None

        candles = data.get("data", {}).get("candles", [])

        if not candles or len(candles) < 20:
            return None

        # ---- CORRECT PARSING ----
        df = pd.DataFrame(candles, columns=[
            "timestamp", "open", "high", "low", "close", "volume", "oi"
        ])

        df["timestamp"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("timestamp")

        # Keep last 120 candles
        df = df.tail(120)

        return df

    except Exception as e:
        print(f"Error fetching data for {instrument_key}: {e}")
        return None