class CHOCHDetector:
    def detect_choch(self, swings, candles):
        choch_events = []
        
        # Change of Character (CHOCH) occurs when the most recent structural low is broken (in an uptrend)
        # or structural high is broken (in a downtrend), signaling a potential trend reversal.
        
        if len(swings) < 4:
            return choch_events
            
        for i in range(3, len(swings)):
            curr = swings[i]
            
            # Bearish CHOCH: Price was making HH/HL, then suddenly breaks the last HL to make a LL.
            if curr['type'] == 'LL' and swings[i-1]['type'] == 'LH' and swings[i-2]['type'] == 'HL':
                choch_events.append({
                    "type": "bearish_choch",
                    "broken_level": swings[i-2]['price'],
                    "index": curr['index']
                })
            
            # Bullish CHOCH: Price was making LH/LL, then suddenly breaks the last LH to make a HH.
            elif curr['type'] == 'HH' and swings[i-1]['type'] == 'HL' and swings[i-2]['type'] == 'LH':
                choch_events.append({
                    "type": "bullish_choch",
                    "broken_level": swings[i-2]['price'],
                    "index": curr['index']
                })
                
        return choch_events
