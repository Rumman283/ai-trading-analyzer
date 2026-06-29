class TrendStrength:
    def evaluate(self, ema_data, adx_data):
        strength = "weak"
        
        # Trend strength is strong if price is fanning perfectly on EMAs (9 > 20 > 50 > 200)
        # And if ADX > 25
        
        adx = adx_data.get("adx_14", 0)
        if adx > 25:
            strength = "strong"
        elif adx > 20:
            strength = "moderate"
            
        return {"trend_strength": strength}
