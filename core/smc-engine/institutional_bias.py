class InstitutionalBias:
    def evaluate(self, market_structure, fvgs, order_blocks):
        # Combines higher timeframe/external market structure with recent institutional footprint (OBs, FVGs)
        if market_structure['externalTrend'] == 'bullish':
            # Check if there are recent unmitigated bullish OBs or FVGs supporting the trend
            if any(f['type'] == 'bullish_fvg' for f in fvgs) or any(o['type'] == 'bullish_ob' for o in order_blocks):
                return "bullish"
                
        if market_structure['externalTrend'] == 'bearish':
            if any(f['type'] == 'bearish_fvg' for f in fvgs) or any(o['type'] == 'bearish_ob' for o in order_blocks):
                return "bearish"
                
        return "neutral"
