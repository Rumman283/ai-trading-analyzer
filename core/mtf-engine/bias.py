class HigherTimeframeBias:
    def determine(self, aggregated_data):
        # Weights: 15m > 5m > 1m
        # If 15m is bullish, the overall bias is heavily skewed bullish.
        
        t15 = aggregated_data['15m']['trend']
        t5 = aggregated_data['5m']['trend']
        t1 = aggregated_data['1m']['trend']
        
        # Determine strict overall bias
        if t15 == 'bullish':
            if t5 == 'bullish':
                return 'bullish'
            else:
                return 'weak_bullish' # 15m is bullish, but 5m is pulling back
                
        if t15 == 'bearish':
            if t5 == 'bearish':
                return 'bearish'
            else:
                return 'weak_bearish'
                
        return 'neutral'
