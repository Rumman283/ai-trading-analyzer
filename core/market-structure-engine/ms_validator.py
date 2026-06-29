class MSValidator:
    def score_confidence(self, external_trend, internal_trend, bos_events, choch_events):
        confidence = 50 # Base neutral
        
        # Trend alignment adds huge confidence
        if external_trend == internal_trend and external_trend != "sideways":
            confidence += 25
            
        # Recent BOS confirms trend continuation
        if bos_events:
            confidence += 15
            
        # Recent CHOCH adds volatility/reversal uncertainty unless confirmed
        if choch_events:
            # If we had a CHOCH but internal trend hasn't aligned yet, lower confidence
            if external_trend != internal_trend:
                confidence -= 10
                
        # Cap
        return min(max(confidence, 0), 100)
