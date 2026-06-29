class DisplacementDetector:
    def detect(self, candles):
        displacements = []
        # Displacement is a large, high-momentum candle that breaks structure or initiates a move.
        # It typically has a massive body relative to its wicks and surrounding candles.
        
        if not candles:
            return displacements
            
        # Calculate average body range of the last 20 candles
        avg_body = sum(c['body_percent'] * c['range'] / 100 for c in candles[-20:]) / min(20, len(candles))
        
        for c in candles[-5:]: # Only care about recent displacement
            body_size = c['body_percent'] * c['range'] / 100
            if body_size > avg_body * 2.5 and c['body_percent'] > 70:
                displacements.append({
                    "type": "bullish_displacement" if c['bullish'] else "bearish_displacement",
                    "index": c['index'],
                    "price": c['close']
                })
                
        return displacements
