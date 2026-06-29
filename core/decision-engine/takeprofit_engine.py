class TakeProfitEngine:
    def determine(self, bias, entry_price, smc_payload, ms_payload):
        # Take profit should target resting liquidity pools or opposing PD zones
        tp = entry_price
        
        liquidity = ms_payload.get('liquidity', [])
        
        if bias == 'bullish':
            # Target Buy-side Liquidity (Equal Highs)
            eqh = [pool['price'] for pool in liquidity if pool['type'] in ['equal_highs', 'recent_high'] and pool['price'] > entry_price]
            if eqh:
                tp = eqh[-1]
            else:
                tp = entry_price * 1.01 # Fallback 1%
                
        elif bias == 'bearish':
            # Target Sell-side Liquidity (Equal Lows)
            eql = [pool['price'] for pool in liquidity if pool['type'] in ['equal_lows', 'recent_low'] and pool['price'] < entry_price]
            if eql:
                tp = eql[-1]
            else:
                tp = entry_price * 0.99 # Fallback 1%
                
        return round(tp, 5)
