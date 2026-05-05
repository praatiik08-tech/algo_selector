from core.market_scanner import scan_market
from core.trade_logger import log_trades
from core.live_trader import place_all_trades
from core.gtt_streamer import start_gtt_stream


def main():
    print("🚀 LIVE SYSTEM + TRAILING ENGINE\n")

    capital = float(input("Enter capital: "))

    df = scan_market()

    if df is None or df.empty:
        print("No trades")
        return

    df = df.sort_values(by="score", ascending=False).head(5)

    print("\nTOP 5 LIVE TRADES:")
    print(df[["symbol", "entry", "sl", "target", "trade_type", "qty"]])

    log_trades(df)

    gtt_map = place_all_trades(df)

    if gtt_map:
        start_gtt_stream(gtt_map, df)


if __name__ == "__main__":
    main()