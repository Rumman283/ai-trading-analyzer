import numpy as np

class BollingerCalculator:
    def calculate(self, close_prices, period=20, std_dev=2):
        if len(close_prices) < period:
            return {"bb_upper": None, "bb_lower": None, "bb_mid": None}
            
        prices = np.array(close_prices, dtype=float)
        recent_prices = prices[-period:]
        
        sma = np.mean(recent_prices)
        std = np.std(recent_prices)
        
        upper = sma + (std_dev * std)
        lower = sma - (std_dev * std)
        
        return {
            "bb_upper": round(upper, 4),
            "bb_lower": round(lower, 4),
            "bb_mid": round(sma, 4)
        }
