import upstox_client
from config.settings import ACCESS_TOKEN
from core.risk_manager import RiskManager


risk_manager = RiskManager()


def start_gtt_stream(gtt_map, trades_df):

    configuration = upstox_client.Configuration()
    configuration.access_token = ACCESS_TOKEN

    streamer = upstox_client.PortfolioDataStreamer(
        upstox_client.ApiClient(configuration),
        order_update=True,
        position_update=True,
        gtt_update=True
    )

    # REGISTER FULL TRADE DATA
    for _, row in trades_df.iterrows():
        symbol = row["symbol"]
        gtt_id = gtt_map[symbol]

        risk_manager.register_trade(row, gtt_id)

    def on_open():
        print("✅ WebSocket Connected")

    def on_message(message):
        try:
            data = message

            if data.get("update_type") == "position":
                symbol = data.get("trading_symbol")
                pnl = float(data.get("pnl", 0))

                risk_manager.update_pnl(symbol, pnl)

        except Exception as e:
            print("Error:", e)

    streamer.on("open", on_open)
    streamer.on("message", on_message)

    streamer.connect()