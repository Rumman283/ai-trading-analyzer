class EntryEngine:
    def determine(self, bias, current_price, smc_payload):
        # Ideal entry is at the proximal edge of an Order Block or FVG
        entry = current_price
        
        if bias == 'bullish':
            obs = smc_payload.get('orderBlocks', [])
            if obs:
                # Top edge of the latest bullish OB
                bullish_obs = [ob for ob in obs if ob['type'] == 'bullish_ob']
                if bullish_obs:
                    entry = bullish_obs[-1]['top']
                    
        elif bias == 'bearish':
            obs = smc_payload.get('orderBlocks', [])
            if obs:
                # Bottom edge of the latest bearish OB
                bearish_obs = [ob for ob in obs if ob['type'] == 'bearish_ob']
                if bearish_obs:
                    entry = bearish_obs[-1]['bottom']
                    
        return round(entry, 5)
