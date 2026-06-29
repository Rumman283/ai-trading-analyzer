class TrendClassifier:
    def classify(self, swings):
        if not swings or len(swings) < 2:
            return "sideways"
            
        recent_swings = swings[-4:] # Look at last 4 swings to determine trend
        
        # Bullish: sequence of HH and HL
        is_bullish = all(s['type'] in ['HH', 'HL'] for s in recent_swings)
        
        # Bearish: sequence of LH and LL
        is_bearish = all(s['type'] in ['LH', 'LL'] for s in recent_swings)
        
        if is_bullish:
            return "bullish"
        elif is_bearish:
            return "bearish"
        else:
            # Transition or sideways
            if len(recent_swings) >= 2:
                last_two = [s['type'] for s in recent_swings[-2:]]
                if last_two == ['LH', 'HL'] or last_two == ['HL', 'LH']:
                    return "transition"
            return "sideways"
