import requests
from config.settings import ACCESS_TOKEN


BASE_URL = "https://api.upstox.com/v3/order/gtt/place"


def place_all_trades(trades_df):
    print("\n🚀 Placing LIVE GTT Orders...\n")

    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {ACCESS_TOKEN}",
    }

    gtt_map = {}

    for _, trade in trades_df.iterrows():
        symbol = trade["symbol"]
        qty = int(trade["qty"])
        entry = float(trade["entry"])
        target = float(trade["target"])
        sl = float(trade["sl"])
        instrument = trade["instrument_key"]
        trade_type = trade["trade_type"]

        entry_trigger = "ABOVE" if trade_type == "BUY" else "BELOW"

        data = {
            "type": "MULTIPLE",
            "quantity": qty,
            "product": "I",
            "instrument_token": instrument,
            "transaction_type": trade_type,
            "rules": [
                {"strategy": "ENTRY", "trigger_type": entry_trigger, "trigger_price": entry},
                {"strategy": "TARGET", "trigger_type": "IMMEDIATE", "trigger_price": target},
                {"strategy": "STOPLOSS", "trigger_type": "IMMEDIATE", "trigger_price": sl},
            ],
        }

        try:
            response = requests.post(BASE_URL, json=data, headers=headers)
            result = response.json()

            if result.get("status") == "success":
                gtt_id = result["data"]["gtt_order_ids"][0]
                print(f"✅ {symbol} GTT → {gtt_id}")
                gtt_map[symbol] = gtt_id
            else:
                print(f"❌ {symbol} ERROR:", result)

        except Exception as e:
            print(f"❌ {symbol} Exception:", str(e))

    return gtt_map