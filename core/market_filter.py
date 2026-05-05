from broker_api import get_ltp_batch


def get_market_trend():
    data = get_ltp_batch(["NIFTY50"])

    if "NIFTY50" not in data:
        return "SIDEWAYS"

    ltp = data["NIFTY50"]

    # Simple logic (can upgrade later)
    if ltp > 20000:
        return "UP"
    else:
        return "DOWN"