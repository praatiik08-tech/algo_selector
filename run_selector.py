import os
import pandas as pd
from datetime import datetime

from core.market_scanner import scan_market
from core.trade_selector import select_top_trades
from core.position_sizer import calculate_position_size
from core.trade_logger import log_trades
from core.live_monitor import monitor_trades
from core.market_filter import get_market_trend
from broker_api import get_ltp_batch
from config.settings import TRADE_LOG_FILE


def reset_trade_log():
    if os.path.exists(TRADE_LOG_FILE):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        archive_file = f"data/trade_log_{timestamp}.csv"
        os.rename(TRADE_LOG_FILE, archive_file)
        print(f"Previous trade log archived: {archive_file}")

    df = pd.DataFrame({
        "date": pd.Series(dtype="str"),
        "symbol": pd.Series(dtype="str"),
        "trade_type": pd.Series(dtype="str"),
        "entry": pd.Series(dtype="float"),
        "sl": pd.Series(dtype="float"),
        "target": pd.Series(dtype="float"),
        "qty": pd.Series(dtype="int"),
        "status": pd.Series(dtype="str"),
        "entry_price": pd.Series(dtype="float"),
        "exit_price": pd.Series(dtype="float"),
        "pnl": pd.Series(dtype="float"),
        "exit_reason": pd.Series(dtype="str"),
    })

    df.to_csv(TRADE_LOG_FILE, index=False)
    print("New trading day started\n")


def main():
    print("Starting Algo Selector System...\n")

    # Step 1: Reset trade log
    reset_trade_log()

    # Step 2: Scan market
    print("Scanning market...\n")
    market_data = scan_market()

    if market_data is None or len(market_data) == 0:
        print("No market data found.")
        return

    print(f"Market scanned: {len(market_data)} stocks\n")

    # Step 3: Select trades
    print("Selecting top trades...\n")
    top_trades = select_top_trades(market_data)

    if top_trades is None or len(top_trades) == 0:
        print("No trades selected today.")
        return

    # Step 4: Market trend filter
    market_trend = get_market_trend()
    print(f"Market Trend: {market_trend}\n")

    if market_trend == "UP":
        top_trades = top_trades[top_trades["trade_type"] == "BUY"]
    elif market_trend == "DOWN":
        top_trades = top_trades[top_trades["trade_type"] == "SELL"]

    if len(top_trades) == 0:
        print("No trades after market filter.")
        return

    # Step 5: Take top 5 only
    top_trades = top_trades.head(5)

    print("TOP TRADES FOR TODAY:")
    print(top_trades, "\n")

    # Step 6: Position sizing (RISK BASED)
    top_trades["qty"] = top_trades.apply(
        lambda row: calculate_position_size(row["entry"], row["sl"]),
        axis=1
    )

    # Remove invalid qty trades
    top_trades = top_trades[top_trades["qty"] > 0]

    if len(top_trades) == 0:
        print("No valid trades after position sizing.")
        return

    print("Trades after position sizing:")
    print(top_trades[["symbol", "entry", "sl", "qty"]], "\n")

    # Step 7: Log trades
    log_trades(top_trades)

    # Step 8: Start monitoring
    print("Starting live monitoring...\n")
    monitor_trades(get_ltp_batch)


if __name__ == "__main__":
    main()