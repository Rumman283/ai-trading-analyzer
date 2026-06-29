class CandleParser:
    def parse(self, raw_candle, prev_close=None):
        """
        Translates a raw OpenCV vision candle object to OHLC logic.
        Vision coords: y increases downwards. 
        So a smaller Y is a HIGHER price visually.
        """
        # Invert Y to represent price conceptually
        high = -raw_candle["wickTop"]
        low = -raw_candle["wickBottom"]
        
        body_top = -raw_candle["bodyTop"]
        body_bottom = -raw_candle["bodyBottom"]
        
        color = raw_candle["color"]
        bullish = (color == "bullish")
        
        if bullish:
            close_price = body_top
            open_price = body_bottom
        else:
            open_price = body_top
            close_price = body_bottom
            
        return {
            "id": raw_candle.get("id"),
            "open": open_price,
            "high": high,
            "low": low,
            "close": close_price,
            "bullish": bullish,
            "x": raw_candle["x"]
        }
