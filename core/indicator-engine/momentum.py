class MomentumCalculator:
    def score(self, rsi_data, macd_data):
        score = 50
        
        if rsi_data.get("rsi_14"):
            rsi = rsi_data["rsi_14"]
            if rsi > 60: score += 15
            elif rsi > 50: score += 5
            elif rsi < 40: score -= 15
            elif rsi < 50: score -= 5
            
        if macd_data.get("hist"):
            hist = macd_data["hist"]
            if hist > 0: score += 20
            elif hist < 0: score -= 20
            
        return {"momentum_score": max(min(score, 100), 0)}
