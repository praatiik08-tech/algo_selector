import upstox_client
from config.settings import ACCESS_TOKEN
from core.risk_manager import RiskManager


risk_manager = RiskManager()


def start_gtt_stream(gtt_map):

    print("\n🚀 Starting GTT WebSocket Stream...\n")

    configuration = upstox_client.Configuration()
    configuration.access_token = ACCESS_TOKEN

    streamer = upstox_client.PortfolioDataStreamer(
        upstox_client.ApiClient(configuration),
        order_update=True,
        position_update=True,
        holding_update=False,
        gtt_update=True
    )

    # REGISTER TRADES
    for symbol, gtt_id in gtt_map.items():
        risk_manager.register_trade(symbol, gtt_id)

    def on_open():
        print("✅ Connected to Upstox WebSocket")

    def on_message(message):
        try:
            data = message

            update_type = data.get("update_type")

            # 🔥 HANDLE GTT EVENTS
            if update_type == "gtt_order":
                symbol = data.get("trading_symbol")
                status = data.get("status")

                print(f"\n📡 {symbol} → {status}")

            # 🔥 HANDLE POSITION PnL
            if update_type == "position":
                symbol = data.get("trading_symbol")
                pnl = float(data.get("pnl", 0))

                risk_manager.update_pnl(symbol, pnl)

        except Exception as e:
            print("Error:", e)

    def on_error(error):
        print("❌ WebSocket Error:", error)

    def on_close():
        print("🔴 WebSocket Closed")

    streamer.on("open", on_open)
    streamer.on("message", on_message)
    streamer.on("error", on_error)
    streamer.on("close", on_close)

    streamer.connect()