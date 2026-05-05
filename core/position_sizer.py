def calculate_position_size(entry, sl):
    from config.settings import RISK_PER_TRADE

    risk_per_share = abs(entry - sl)

    if risk_per_share == 0:
        return 0

    qty = int(RISK_PER_TRADE / risk_per_share)

    return max(qty, 1)