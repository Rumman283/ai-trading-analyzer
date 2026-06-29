class ConflictDetector:
    def check(self, aggregated_data):
        # Conflict = TRUE if there is strong directional disagreement
        # Example: 1m Bullish, 5m Bearish, 15m Bearish
        
        t15 = aggregated_data['15m']['trend']
        t5 = aggregated_data['5m']['trend']
        t1 = aggregated_data['1m']['trend']
        
        # Conflict exists if the two higher timeframes agree, but the lowest contradicts
        # Or if the highest contradicts the middle.
        
        if t15 in ['bullish', 'bearish'] and t5 in ['bullish', 'bearish']:
            if t15 != t5:
                return True
                
        # Heavy SMC conflict
        b15 = aggregated_data['15m']['bias']
        b5 = aggregated_data['5m']['bias']
        if b15 in ['bullish', 'bearish'] and b5 in ['bullish', 'bearish'] and b15 != b5:
            return True
            
        return False
