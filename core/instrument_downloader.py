import requests
import pandas as pd
import os
import time
from config.settings import ACCESS_TOKEN, INSTRUMENT_FILE

SEARCH_URL = "https://api.upstox.com/v2/instruments/search"

# NIFTY 100 STOCK LIST
NIFTY100 = [
    "RELIANCE","HDFCBANK","ICICIBANK","INFY","TCS","KOTAKBANK","LT","SBIN","AXISBANK","ITC",
    "HINDUNILVR","ASIANPAINT","MARUTI","SUNPHARMA","TITAN","ULTRACEMCO","NESTLEIND","WIPRO",
    "BAJFINANCE","BAJAJFINSV","ONGC","NTPC","POWERGRID","M&M","TATAMOTORS","TATASTEEL",
    "HCLTECH","TECHM","INDUSINDBK","ADANIENT","ADANIPORTS","JSWSTEEL","GRASIM","BRITANNIA",
    "CIPLA","COALINDIA","DRREDDY","EICHERMOT","HEROMOTOCO","HINDALCO","BPCL","DIVISLAB",
    "APOLLOHOSP","BAJAJ-AUTO","SHRIRAMFIN","LTIM","SBILIFE","HDFCLIFE","ICICIPRULI",
    "PIDILITIND","DMART","ABB","SIEMENS","HAVELLS","BANKBARODA","PNB","INDIGO","DABUR",
    "GODREJCP","LUPIN","MARICO","MUTHOOTFIN","NAUKRI","PEL","RECLTD","SBICARD","TORNTPHARM",
    "UPL","VEDL","ZEEL","CANBK","IDFCFIRSTB","AUBANK","AMBUJACEM","ACC","BANDHANBNK",
    "BERGEPAINT","BIOCON","BOSCHLTD","COLPAL","CONCOR","CUMMINSIND","DLF","GAIL","GLAND",
    "ICICIGI","IGL","IRCTC","JUBLFOOD","LICI","NMDC","OBEROIRLTY","OFSS","PAGEIND","PETRONET",
    "PFC","POLYCAB","SAIL","SRF","TATACONSUM","TVSMOTOR","UBL","UNITDSPR","YESBANK","ZYDUSLIFE"
]

def download_instruments():
    print("Building NIFTY 100 instrument file from Upstox API...")

    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {ACCESS_TOKEN}'
    }

    instrument_list = []

    for symbol in NIFTY100:
        params = {
            'query': symbol,
            'exchanges': 'NSE',
            'segments': 'EQ'
        }

        try:
            response = requests.get(SEARCH_URL, headers=headers, params=params)

            if response.status_code != 200:
                print(f"Error for {symbol}: {response.status_code}")
                continue

            data = response.json()

            if data['status'] == 'success' and len(data['data']) > 0:
                instrument = data['data'][0]

                instrument_list.append({
                    'instrument_key': instrument['instrument_key'],
                    'exchange_token': instrument['exchange_token'],  # IMPORTANT
                    'trading_symbol': instrument['trading_symbol'],
                    'exchange': instrument['exchange'],
                    'tick_size': instrument['tick_size'],
                    'lot_size': instrument['lot_size'],
                    'freeze_quantity': instrument.get('freeze_quantity', 0)
                })

                print(f"Added: {symbol}")

            time.sleep(0.3)

        except Exception as e:
            print(f"Error processing {symbol}: {e}")

    df = pd.DataFrame(instrument_list)
    os.makedirs("data", exist_ok=True)
    df.to_csv(INSTRUMENT_FILE, index=False)

    print("\nNIFTY 100 Instruments file created.")
    print("Total Stocks:", len(df))


if __name__ == "__main__":
    download_instruments()