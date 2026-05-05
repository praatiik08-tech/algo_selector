import pandas as pd
import time
from datetime import datetime

from config.settings import TRADE_LOG_FILE, MAX_DAILY_LOSS


MARKET_CLOSE_HOUR = 15
MARKET_CLOSE_MINUTE = 30


def is_market_closed():
    now = datetime.now()
    return now.hour > MARKET_CLOSE_HOUR or (
        now.hour == MARKET_CLOSE_HOUR and now.minute >= MARKET_CLOSE_MINUTE
    )


def monitor_trades(get_ltp_batch):
    print("Starting Live Trade Monitor...")

    trades = pd.read_csv(TRADE_LOG_FILE)

    open_trades = {}
    closed_trades = {}
    closed_records = []
    closed_pnl_list = []

    while True:
        try:
            now = datetime.now()

            # 🚨 MARKET CLOSE EXIT
            if is_market_closed():
                print("\n🚨 MARKET CLOSED → EXIT ALL")

                symbols = trades["symbol"].tolist()
                ltp_data = get_ltp_batch(symbols)

                for _, row in trades.iterrows():
                    symbol = row["symbol"]

                    if symbol in closed_trades:
                        continue

                    if symbol not in open_trades:
                        continue

                    ltp = ltp_data.get(symbol, 0)
                    if ltp == 0:
                        continue

                    entry = row["entry"]
                    qty = row["qty"]
                    trade_type = row["trade_type"]

                    pnl = (ltp - entry) * qty if trade_type == "BUY" else (entry - ltp) * qty

                    closed_trades[symbol] = True
                    closed_pnl_list.append(pnl)

                    closed_records.append({
                        "symbol": symbol,
                        "entry": entry,
                        "exit": ltp,
                        "pnl": round(pnl, 2),
                        "status": "MARKET_CLOSE"
                    })

                pd.DataFrame(closed_records).to_csv("data/final_trade_report.csv", index=False)

                print("✅ Market closed → trades saved")
                break

            symbols = trades["symbol"].tolist()
            ltp_data = get_ltp_batch(symbols)

            floating_pnl = 0
            booked_pnl = sum(closed_pnl_list)

            print("\n================ TRADE REPORT ================")
            print("Time:", now.strftime("%H:%M:%S"))

            print("\n--- OPEN TRADES ---")

            for _, row in trades.iterrows():
                symbol = row["symbol"]

                if symbol in closed_trades:
                    continue

                ltp = ltp_data.get(symbol, 0)
                if ltp == 0:
                    continue

                entry = row["entry"]
                sl = row["sl"]
                target = row["target"]
                qty = row["qty"]
                trade_type = row["trade_type"]

                # 🔥 HYBRID ENTRY LOGIC
                if symbol not in open_trades:

                    buffer = entry * 0.002  # 0.2%

                    # 1. BREAKOUT ENTRY
                    if trade_type == "BUY" and ltp > entry + buffer:
                        open_trades[symbol] = ltp
                        print(f"{symbol} BREAKOUT ENTRY @ {ltp}")
                        continue

                    if trade_type == "SELL" and ltp < entry - buffer:
                        open_trades[symbol] = ltp
                        print(f"{symbol} BREAKDOWN ENTRY @ {ltp}")
                        continue

                    # 2. PULLBACK ENTRY (🔥 THIS FIXES YOUR ISSUE)
                    if trade_type == "BUY" and abs(ltp - entry) <= buffer:
                        open_trades[symbol] = ltp
                        print(f"{symbol} PULLBACK ENTRY @ {ltp}")
                        continue

                    if trade_type == "SELL" and abs(ltp - entry) <= buffer:
                        open_trades[symbol] = ltp
                        print(f"{symbol} PULLBACK ENTRY @ {ltp}")
                        continue

                    continue

                # ---- PnL ----
                pnl = (ltp - entry) * qty if trade_type == "BUY" else (entry - ltp) * qty

                # TARGET
                if trade_type == "BUY" and ltp >= target:
                    pnl = (target - entry) * qty
                    closed_trades[symbol] = True
                    closed_pnl_list.append(pnl)
                    print(f"{symbol} TARGET HIT PnL:{round(pnl,2)}")
                    continue

                if trade_type == "SELL" and ltp <= target:
                    pnl = (entry - target) * qty
                    closed_trades[symbol] = True
                    closed_pnl_list.append(pnl)
                    print(f"{symbol} TARGET HIT PnL:{round(pnl,2)}")
                    continue

                # SL
                if trade_type == "BUY" and ltp <= sl:
                    pnl = (sl - entry) * qty
                    closed_trades[symbol] = True
                    closed_pnl_list.append(pnl)
                    print(f"{symbol} SL HIT PnL:{round(pnl,2)}")
                    continue

                if trade_type == "SELL" and ltp >= sl:
                    pnl = (entry - sl) * qty
                    closed_trades[symbol] = True
                    closed_pnl_list.append(pnl)
                    print(f"{symbol} SL HIT PnL:{round(pnl,2)}")
                    continue

                print(f"{symbol} PnL: {round(pnl,2)}")
                floating_pnl += pnl

            print("\n--- CLOSED TRADES ---")
            if closed_pnl_list:
                for i, pnl in enumerate(closed_pnl_list):
                    print(f"Trade {i+1} PnL:{round(pnl,2)}")
            else:
                print("None")

            total = floating_pnl + booked_pnl

            print("\n-----------------------------------------------")
            print(f"Floating PnL : {round(floating_pnl,2)}")
            print(f"Booked  PnL : {round(booked_pnl,2)}")
            print(f"TOTAL   PnL : {round(total,2)}")
            print(f"Max Daily Loss Limit : {MAX_DAILY_LOSS}")
            print("===============================================")

            if total <= -MAX_DAILY_LOSS:
                print("🚨 MAX LOSS HIT → STOP")
                break

            time.sleep(20)

        except Exception as e:
            print("Monitor error:", e)
            time.sleep(5)