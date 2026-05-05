from config.settings import CAPITAL_PER_TRADE, RISK_PER_TRADE


def score_stock(df):
    last = df.iloc[-1]

    score = 0

    # ---- SCORING ----
    if last["rsi"] < 40:
        score += 30
    elif last["rsi"] < 50:
        score += 15

    if last["trend"] == "UP":
        score += 30
    else:
        score += 10

    if last["zone"] == "Demand":
        score += 30
    elif last["zone"] == "Supply":
        score += 20

    if score < 40:
        return None

    trade_type = "BUY" if last["trend"] == "UP" else "SELL"

    entry = last["close"]

    # 🔥 CAPITAL BASED POSITION
    qty = int(CAPITAL_PER_TRADE / entry)

    if qty == 0:
        return None

    # 🔥 FIXED RISK
    risk_per_share = RISK_PER_TRADE / qty

    if trade_type == "BUY":
        sl = entry - risk_per_share
        target = entry + (risk_per_share * 2)   # minimum 1:2 RR
    else:
        sl = entry + risk_per_share
        target = entry - (risk_per_share * 2)

    return {
        "symbol": last["symbol"],
        "entry": round(entry, 2),
        "sl": round(sl, 2),
        "target": round(target, 2),
        "trade_type": trade_type,
        "score": score,
        "qty": qty
    }