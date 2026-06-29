class RiskFilters:
    def evaluate(self, mtf_payload, ind_payload, smc_payload, confidence):
        # Timeframe Conflict
        if mtf_payload.get('conflict', False):
            return True, "Timeframe Conflict detected"
            
        # Low Confidence Threshold
        if confidence < 70:
            return True, f"Confidence too low ({confidence} < 70)"
            
        # Trend / Volatility Filters
        if ind_payload.get('trendStrength', {}).get('trendStrength') == 'weak':
            return True, "Weak trend strength"
            
        if ind_payload.get('volatility', {}).get('state') == 'low_volatility':
            return True, "Low volatility squeeze (Choppy market)"
            
        # Institutional Bias agreement
        if smc_payload.get('bias') == 'neutral':
            return True, "Neutral institutional bias"
            
        if mtf_payload.get('overallBias') != smc_payload.get('bias'):
            return True, "SMC Bias conflicts with MTF Bias"
            
        return False, "Pass"
