import numpy as np

class SMACalculator:
    def calculate(self, close_prices, periods=[20, 50]):
        smas = {}
        if not close_prices or len(close_prices) == 0:
            return smas
            
        prices = np.array(close_prices, dtype=float)
        
        for p in periods:
            if len(prices) < p:
                smas[f"sma_{p}"] = None
                continue
                
            sma_val = np.mean(prices[-p:])
            smas[f"sma_{p}"] = round(sma_val, 4)
            
        return smas
