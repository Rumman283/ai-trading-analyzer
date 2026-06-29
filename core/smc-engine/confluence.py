class ConfluenceEngine:
    def score(self, bias, pd_zones, sweeps, displacements):
        confidence = 50
        
        # Confluence builds when multiple institutional factors align
        if bias == 'bullish':
            if pd_zones['discount']: confidence += 20
            if any(s['type'] == 'sell_side_sweep' for s in sweeps): confidence += 15
            if any(d['type'] == 'bullish_displacement' for d in displacements): confidence += 10
            
        elif bias == 'bearish':
            if pd_zones['premium']: confidence += 20
            if any(s['type'] == 'buy_side_sweep' for s in sweeps): confidence += 15
            if any(d['type'] == 'bearish_displacement' for d in displacements): confidence += 10
            
        # Neutral bias bleeds confidence
        if bias == 'neutral':
            confidence -= 10
            
        return min(max(confidence, 0), 100)
