import numpy as np

class RSICalculator:
    def calculate(self, close_prices, period=14):
        if len(close_prices) < period + 1:
            return {"rsi_14": None, "state": "neutral"}
            
        prices = np.array(close_prices, dtype=float)
        deltas = np.diff(prices)
        
        seed = deltas[:period]
        up = seed[seed >= 0].sum() / period
        down = -seed[seed < 0].sum() / period
        
        if down == 0:
            rsi = 100.
        else:
            rs = up / down
            rsi = 100. - (100. / (1. + rs))
            
        # smoothed rsi
        for delta in deltas[period:]:
            upval = delta if delta > 0 else 0.
            downval = -delta if delta < 0 else 0.
            
            up = (up * (period - 1) + upval) / period
            down = (down * (period - 1) + downval) / period
            
            if down == 0:
                rsi = 100.
            else:
                rs = up / down
                rsi = 100. - (100. / (1. + rs))
                
        rsi = round(rsi, 2)
        state = "neutral"
        if rsi > 70: state = "overbought"
        elif rsi < 30: state = "oversold"
        
        return {"rsi_14": rsi, "state": state}
