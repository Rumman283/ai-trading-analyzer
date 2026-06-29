import numpy as np

class EMACalculator:
    def calculate(self, close_prices, periods=[9, 20, 50, 100, 200]):
        emas = {}
        if not close_prices or len(close_prices) == 0:
            return emas
            
        prices = np.array(close_prices, dtype=float)
        
        for p in periods:
            if len(prices) < p:
                emas[f"ema_{p}"] = None
                continue
                
            # Alpha for EMA
            alpha = 2 / (p + 1)
            # Initialize with SMA for the first period
            sma = np.mean(prices[:p])
            ema = [sma]
            
            for price in prices[p:]:
                ema.append((price - ema[-1]) * alpha + ema[-1])
                
            emas[f"ema_{p}"] = round(ema[-1], 4)
            
        return emas
        
    def detect_crosses(self, emas):
        crosses = []
        
        # We need historical EMAs to accurately detect a cross on the very last candle,
        # but based on the requirement, we check conditions. A true cross needs t-1 state.
        # For this engine, we will return the "State" (e.g. 9 > 20) and flag Golden/Death
        
        if emas.get("ema_9") and emas.get("ema_20"):
            crosses.append({"type": "ema_cross", "bullish": bool(emas["ema_9"] > emas["ema_20"])})
            
        if emas.get("ema_50") and emas.get("ema_200"):
            if emas["ema_50"] > emas["ema_200"]:
                crosses.append({"type": "golden_cross"})
            elif emas["ema_50"] < emas["ema_200"]:
                crosses.append({"type": "death_cross"})
                
        return crosses
