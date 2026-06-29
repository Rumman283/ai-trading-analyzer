class VWAPCalculator:
    def calculate(self, candles):
        # VWAP usually resets daily. Since we only have a generic OHLC history,
        # we calculate a rolling approximation or anchored VWAP over the history.
        if not candles:
            return {"vwap": None}
            
        cumulative_tp_vol = 0
        cumulative_vol = 0
        
        for c in candles:
            # Typical Price = (High + Low + Close) / 3
            tp = (c['high'] + c['low'] + c['close']) / 3
            # Mock volume to 1 if missing (standard for raw tick extraction)
            vol = c.get('volume', 1) 
            
            cumulative_tp_vol += tp * vol
            cumulative_vol += vol
            
        if cumulative_vol == 0:
            return {"vwap": None}
            
        vwap = cumulative_tp_vol / cumulative_vol
        return {"vwap": round(vwap, 4)}
