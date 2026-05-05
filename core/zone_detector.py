def detect_zones(df):
    """
    Add simple demand/supply zone + trend
    MUST return DataFrame
    """

    df = df.copy()

    # ---- TREND (simple VWAP based) ----
    df["trend"] = df.apply(
        lambda row: "UP" if row["close"] > row["vwap"] else "DOWN",
        axis=1
    )

    # ---- ZONE DETECTION (basic logic) ----
    df["zone"] = "None"

    for i in range(2, len(df)):
        # Demand zone (price bouncing up)
        if df["low"].iloc[i] > df["low"].iloc[i-1] > df["low"].iloc[i-2]:
            df.at[df.index[i], "zone"] = "Demand"

        # Supply zone (price falling)
        elif df["high"].iloc[i] < df["high"].iloc[i-1] < df["high"].iloc[i-2]:
            df.at[df.index[i], "zone"] = "Supply"

    return df