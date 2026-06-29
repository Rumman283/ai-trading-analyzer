class OHLCValidator:
    def is_valid(self, candle):
        if not all(k in candle for k in ("open", "high", "low", "close")):
            return False
            
        # High must be the highest value
        if candle["high"] < candle["open"] or candle["high"] < candle["close"]:
            return False
            
        # Low must be the lowest value
        if candle["low"] > candle["open"] or candle["low"] > candle["close"]:
            return False
            
        return True
