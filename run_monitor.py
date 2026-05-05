import os
import pandas as pd
from datetime import datetime
from core.live_monitor import monitor_trades
from core.trade_logger import initialize_trade_log

TRADE_LOG_FILE = "data/trade_log.csv"


def reset_daily_trade_log():
    # If file exists, archive it
    if os.path.exists(TRADE_LOG_FILE):
        today = datetime.now().strftime("%Y-%m-%d")
        archive_file = f"data/trade_log_{today}.csv"
        os.rename(TRADE_LOG_FILE, archive_file)
        print(f"Previous trade log archived: {archive_file}")

    # Create fresh file
    initialize_trade_log()
    print("New fresh trade_log.csv created for today\n")


if __name__ == "__main__":
    reset_daily_trade_log()
    monitor_trades()