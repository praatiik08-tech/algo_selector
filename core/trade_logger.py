import pandas as pd
import os
from config.settings import TRADE_LOG_FILE


def log_trades(trades_df):
    # Ensure folder exists
    if not os.path.exists("data"):
        os.makedirs("data")

    # If file doesn't exist OR empty → create fresh
    if not os.path.exists(TRADE_LOG_FILE) or os.path.getsize(TRADE_LOG_FILE) == 0:
        trades_df.to_csv(TRADE_LOG_FILE, index=False)
        print(f"Trades logged (new file) → {TRADE_LOG_FILE}")
        return

    try:
        log_df = pd.read_csv(TRADE_LOG_FILE)
    except Exception:
        # If corrupted/empty → overwrite
        trades_df.to_csv(TRADE_LOG_FILE, index=False)
        print(f"Trades logged (recovered file) → {TRADE_LOG_FILE}")
        return

    # Append new trades
    updated_df = pd.concat([log_df, trades_df], ignore_index=True)

    updated_df.to_csv(TRADE_LOG_FILE, index=False)

    print(f"Trades logged → {TRADE_LOG_FILE}")