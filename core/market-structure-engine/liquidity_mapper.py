class LiquidityMapper:
    def map_liquidity(self, external_swings, internal_swings):
        liquidity_pools = []
        
        # Combine all swings to find clusters of equal highs/lows
        all_swings = external_swings + internal_swings
        highs = [s for s in all_swings if s['type'] in ['HH', 'LH']]
        lows = [s for s in all_swings if s['type'] in ['LL', 'HL']]
        
        # Detect Equal Highs (EQH)
        for i in range(len(highs)):
            for j in range(i + 1, len(highs)):
                # If price is within 0.05% of each other, consider it EQH
                if abs(highs[i]['price'] - highs[j]['price']) / highs[i]['price'] < 0.0005:
                    liquidity_pools.append({
                        "type": "equal_highs",
                        "price": highs[i]['price'],
                        "indices": [highs[i]['index'], highs[j]['index']]
                    })
                    
        # Detect Equal Lows (EQL)
        for i in range(len(lows)):
            for j in range(i + 1, len(lows)):
                if abs(lows[i]['price'] - lows[j]['price']) / lows[i]['price'] < 0.0005:
                    liquidity_pools.append({
                        "type": "equal_lows",
                        "price": lows[i]['price'],
                        "indices": [lows[i]['index'], lows[j]['index']]
                    })
                    
        return liquidity_pools
