class RiskEngine:
    def calculate_rr(self, entry, sl, tp, bias):
        if entry == sl or entry == tp:
            return 0
            
        risk = abs(entry - sl)
        reward = abs(tp - entry)
        
        if risk == 0:
            return 0
            
        rr = reward / risk
        return round(rr, 2)
