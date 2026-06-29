from bollinger import BollingerCalculator
from atr import ATRCalculator

class VolatilityCalculator:
    def __init__(self):
        self.atr = ATRCalculator()
        self.bb = BollingerCalculator()
        
    def score(self, candles, close_prices):
        # High volatility is indicated by wide Bollinger Bands and high ATR.
        bb_data = self.bb.calculate(close_prices)
        atr_data = self.atr.calculate(candles)
        
        state = "neutral"
        score = 50
        
        if bb_data.get("bb_upper") and bb_data.get("bb_lower") and bb_data.get("bb_mid"):
            band_width = (bb_data["bb_upper"] - bb_data["bb_lower"]) / bb_data["bb_mid"]
            if band_width > 0.05: # > 5% band width is high volatility
                state = "high_volatility"
                score = 80
            elif band_width < 0.01: # < 1% squeeze
                state = "low_volatility"
                score = 20
                
        return {"volatility_score": score, "state": state}
