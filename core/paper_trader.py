def simulate_trade(symbol, entry, sl, target, trade_type, capital_per_trade=25000):
    qty = int(capital_per_trade // entry)

    if qty <= 0:
        qty = 1

    trade = {
        "symbol": symbol,
        "entry": float(entry),
        "sl": float(sl),
        "target": float(target),
        "qty": int(qty),
        "trade_type": trade_type
    }

    return trade