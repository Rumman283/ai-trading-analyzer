class ConfidenceEngine:
    def calculate(self, mtf_payload, smc_payload, ind_payload):
        confidence = 0
        reasons = []
        
        # 1. MTF Alignment
        if mtf_payload.get('alignmentState') == 'Full Alignment':
            confidence += 30
            reasons.append("Full Multi-Timeframe Alignment")
        elif mtf_payload.get('alignmentState') == 'Partial Alignment':
            confidence += 15
            reasons.append("Partial Multi-Timeframe Alignment")
            
        # 2. SMC Detections
        if smc_payload.get('orderBlocks'):
            confidence += 15
            reasons.append("Valid Institutional Order Block")
            
        if smc_payload.get('fvg'):
            confidence += 10
            reasons.append("Fair Value Gap present")
            
        if smc_payload.get('liquiditySweeps'):
            confidence += 15
            reasons.append("Liquidity Sweep confirmed")
            
        # 3. Indicator Confluence
        ema = ind_payload.get('ema', {})
        if ema.get('ema_9') and ema.get('ema_20') and ema.get('ema_50'):
            if ema['ema_9'] > ema['ema_20'] > ema['ema_50']:
                confidence += 10
                reasons.append("Bullish EMA Alignment (9 > 20 > 50)")
            elif ema['ema_9'] < ema['ema_20'] < ema['ema_50']:
                confidence += 10
                reasons.append("Bearish EMA Alignment (9 < 20 < 50)")
                
        if ind_payload.get('trendStrength', {}).get('trendStrength') == 'strong':
            confidence += 10
            reasons.append("Strong Trend (ADX)")
            
        # Cap confidence at 100
        return min(confidence, 100), reasons
