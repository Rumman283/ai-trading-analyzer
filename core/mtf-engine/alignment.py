class AlignmentEngine:
    def evaluate(self, aggregated_data):
        """
        Evaluates structural alignment across 1m, 5m, and 15m timeframes.
        """
        trends = {
            '1m': aggregated_data['1m']['trend'],
            '5m': aggregated_data['5m']['trend'],
            '15m': aggregated_data['15m']['trend']
        }
        
        biases = {
            '1m': aggregated_data['1m']['bias'],
            '5m': aggregated_data['5m']['bias'],
            '15m': aggregated_data['15m']['bias']
        }
        
        # Check Full Alignment
        if trends['15m'] == trends['5m'] == trends['1m'] and trends['15m'] in ['bullish', 'bearish']:
            if biases['15m'] == biases['5m'] == biases['1m'] == trends['15m']:
                return "Full Alignment", 100
                
        # Check Partial Alignment (15m and 5m agree, 1m is pulling back)
        if trends['15m'] == trends['5m'] and trends['15m'] in ['bullish', 'bearish']:
            if trends['1m'] != trends['15m']:
                return "Partial Alignment", 70
                
        # Check Weak Alignment (15m is bullish, but 5m and 1m are bearish)
        if trends['15m'] in ['bullish', 'bearish'] and trends['5m'] != trends['15m']:
            return "Conflict", 30
            
        return "Conflict", 0
