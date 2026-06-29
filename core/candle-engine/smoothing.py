class Smoothing:
    def smooth(self, ohlc_candle):
        """
        Since vision pixel extraction might have minor 1-2px jitter between frames,
        this applies a lightweight smoothing to prevent false micro-fluctuations.
        """
        # A full implementation would apply an exponential moving average on micro-movements
        # For now, we simply pass through or round to nearest pixel/tick size.
        ohlc_candle["open"] = round(ohlc_candle["open"], 1)
        ohlc_candle["high"] = round(ohlc_candle["high"], 1)
        ohlc_candle["low"] = round(ohlc_candle["low"], 1)
        ohlc_candle["close"] = round(ohlc_candle["close"], 1)
        return ohlc_candle
