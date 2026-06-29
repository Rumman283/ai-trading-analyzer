class StopLossEngine:
    def determine(self, bias, entry_price, smc_payload, ms_payload):
        # Stop loss should be placed safely beyond the Order Block or recent structural swing
        sl = entry_price
        
        if bias == 'bullish':
            # Default to structural low
            swings = ms_payload.get('swings', [])
            lows = [s['price'] for s in swings if s['type'] in ['HL', 'LL']]
            
            obs = smc_payload.get('orderBlocks', [])
            bullish_obs = [ob for ob in obs if ob['type'] == 'bullish_ob']
            
            if bullish_obs:
                sl = bullish_obs[-1]['bottom'] # Just below the OB
            elif lows:
                sl = lows[-1]
                
            # Add a small buffer (e.g. 1 tick)
            sl = sl * 0.9995
            
        elif bias == 'bearish':
            swings = ms_payload.get('swings', [])
            highs = [s['price'] for s in swings if s['type'] in ['HH', 'LH']]
            
            obs = smc_payload.get('orderBlocks', [])
            bearish_obs = [ob for ob in obs if ob['type'] == 'bearish_ob']
            
            if bearish_obs:
                sl = bearish_obs[-1]['top']
            elif highs:
                sl = highs[-1]
                
            sl = sl * 1.0005
            
        return round(sl, 5)
