import numpy as np

class ATRCalculator:
    def calculate(self, candles, period=14):
        if len(candles) < period + 1:
            return {"atr_14": None}
            
        true_ranges = []
        for i in range(1, len(candles)):
            c = candles[i]
            prev_c = candles[i-1]
            
            tr1 = c['high'] - c['low']
            tr2 = abs(c['high'] - prev_c['close'])
            tr3 = abs(c['low'] - prev_c['close'])
            
            true_ranges.append(max(tr1, tr2, tr3))
            
        # SMA of TR for simplicity (Wilder's smoothing can also be used)
        atr = np.mean(true_ranges[-period:])
        return {"atr_14": round(atr, 4)}
