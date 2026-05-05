import requests
from config.settings import ACCESS_TOKEN


PLACE_URL = "https://api.upstox.com/v3/order/gtt/place"
CANCEL_URL = "https://api.upstox.com/v3/order/gtt/cancel"
ORDER_URL = "https://api.upstox.com/v2/order/place"


class RiskManager:

    def __init__(self):
        self.trades = {}

    def register_trade(self, trade, gtt_id):
        symbol = trade["symbol"]

        self.trades[symbol] = {
            "gtt_id": gtt_id,
            "entry": float(trade["entry"]),
            "target": float(trade["target"]),
            "sl": float(trade["sl"]),
            "qty": int(trade["qty"]),
            "remaining_qty": int(trade["qty"]),
            "instrument": trade["instrument_key"],
            "type": trade["trade_type"],
            "pnl": 0,
            "booked_levels": []
        }

    def update_pnl(self, symbol, pnl):
        if symbol not in self.trades:
            return

        trade = self.trades[symbol]
        trade["pnl"] = pnl

        print(f"\n📊 {symbol} PnL: {pnl}")

        self.partial_booking(symbol)
        self.scaling(symbol)

    # -------------------------
    # 🔥 PARTIAL BOOKING
    # -------------------------
    def partial_booking(self, symbol):
        trade = self.trades[symbol]
        pnl = trade["pnl"]

        levels = [
            (300, 0.5),
            (700, 0.25)
        ]

        for level, pct in levels:
            if pnl >= level and level not in trade["booked_levels"]:
                qty_to_book = int(trade["remaining_qty"] * pct)

                if qty_to_book <= 0:
                    continue

                print(f"💰 {symbol} BOOKING {qty_to_book} qty at profit {level}")

                self.execute_market_exit(symbol, qty_to_book)

                trade["remaining_qty"] -= qty_to_book
                trade["booked_levels"].append(level)

                # Modify GTT with new qty
                self.modify_gtt(symbol)

    # -------------------------
    # 🔥 SCALING IN
    # -------------------------
    def scaling(self, symbol):
        trade = self.trades[symbol]
        pnl = trade["pnl"]

        if pnl >= 400 and "scaled" not in trade:
            add_qty = int(trade["qty"] * 0.25)

            print(f"📈 {symbol} SCALING IN {add_qty} qty")

            self.execute_market_entry(symbol, add_qty)

            trade["qty"] += add_qty
            trade["remaining_qty"] += add_qty
            trade["scaled"] = True

            self.modify_gtt(symbol)

    # -------------------------
    # 🔥 MARKET EXIT
    # -------------------------
    def execute_market_exit(self, symbol, qty):
        trade = self.trades[symbol]

        headers = {
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }

        transaction = "SELL" if trade["type"] == "BUY" else "BUY"

        data = {
            "quantity": qty,
            "product": "I",
            "validity": "DAY",
            "price": 0,
            "tag": "partial_exit",
            "instrument_token": trade["instrument"],
            "order_type": "MARKET",
            "transaction_type": transaction,
        }

        try:
            res = requests.post(ORDER_URL, json=data, headers=headers)
            print("✅ Exit:", res.json())
        except Exception as e:
            print("Exit error:", e)

    # -------------------------
    # 🔥 MARKET ENTRY (SCALING)
    # -------------------------
    def execute_market_entry(self, symbol, qty):
        trade = self.trades[symbol]

        headers = {
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }

        data = {
            "quantity": qty,
            "product": "I",
            "validity": "DAY",
            "price": 0,
            "tag": "scale_in",
            "instrument_token": trade["instrument"],
            "order_type": "MARKET",
            "transaction_type": trade["type"],
        }

        try:
            res = requests.post(ORDER_URL, json=data, headers=headers)
            print("✅ Scale:", res.json())
        except Exception as e:
            print("Scale error:", e)

    # -------------------------
    # 🔥 MODIFY GTT AFTER CHANGE
    # -------------------------
    def modify_gtt(self, symbol):
        trade = self.trades[symbol]

        print(f"⚙️ Updating GTT for {symbol}")

        # cancel old
        self.cancel_gtt(symbol)

        headers = {
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }

        entry_trigger = "ABOVE" if trade["type"] == "BUY" else "BELOW"

        data = {
            "type": "MULTIPLE",
            "quantity": trade["remaining_qty"],
            "product": "I",
            "instrument_token": trade["instrument"],
            "transaction_type": trade["type"],
            "rules": [
                {"strategy": "ENTRY", "trigger_type": entry_trigger, "trigger_price": trade["entry"]},
                {"strategy": "TARGET", "trigger_type": "IMMEDIATE", "trigger_price": trade["target"]},
                {"strategy": "STOPLOSS", "trigger_type": "IMMEDIATE", "trigger_price": trade["sl"]},
            ],
        }

        try:
            res = requests.post(PLACE_URL, json=data, headers=headers)
            result = res.json()

            if result.get("status") == "success":
                trade["gtt_id"] = result["data"]["gtt_order_ids"][0]
                print(f"✅ New GTT → {trade['gtt_id']}")
            else:
                print("❌ Modify failed:", result)

        except Exception as e:
            print("Modify error:", e)

    def cancel_gtt(self, symbol):
        trade = self.trades[symbol]

        headers = {
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/json"
        }

        data = {"gtt_order_id": trade["gtt_id"]}

        try:
            requests.delete(CANCEL_URL, json=data, headers=headers)
            print(f"❌ Old GTT Cancelled → {symbol}")
        except Exception as e:
            print("Cancel error:", e)