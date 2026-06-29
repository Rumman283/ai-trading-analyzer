class BOSDetector:
    def detect_bos(self, swings, candles):
        bos_events = []
        
        # A Break of Structure (BOS) occurs when price closes beyond the previous Swing High (in an uptrend)
        # or Swing Low (in a downtrend), continuing the structure.
        
        for i in range(2, len(swings)):
            curr = swings[i]
            prev = swings[i-2] # The previous swing of the same type (high vs low)
            
            if curr['type'] == 'HH' and prev['type'] in ['HH', 'LH']:
                # Bullish BOS
                bos_events.append({
                    "type": "bullish_bos",
                    "broken_level": prev['price'],
                    "index": curr['index'],
                    "strength": "strong" if curr['price'] > prev['price'] * 1.001 else "weak"
                })
            elif curr['type'] == 'LL' and prev['type'] in ['LL', 'HL']:
                # Bearish BOS
                bos_events.append({
                    "type": "bearish_bos",
                    "broken_level": prev['price'],
                    "index": curr['index'],
                    "strength": "strong" if curr['price'] < prev['price'] * 0.999 else "weak"
                })
                
        return bos_events
