class FairValueGapDetector:
    def detect(self, candles):
        fvgs = []
        # FVG is formed by 3 candles.
        # Bullish FVG: Low of candle 3 is higher than High of candle 1.
        # Bearish FVG: High of candle 3 is lower than Low of candle 1.
        
        if len(candles) < 3:
            return fvgs
            
        for i in range(2, len(candles)):
            c1 = candles[i-2]
            c2 = candles[i-1] # The displacement candle
            c3 = candles[i]
            
            # Bullish FVG
            if c3['low'] > c1['high']:
                fvgs.append({
                    "type": "bullish_fvg",
                    "top": c3['low'],
                    "bottom": c1['high'],
                    "index": c2['index'],
                    "status": "unmitigated" # Can be partially_filled, fully_mitigated
                })
                
            # Bearish FVG
            elif c3['high'] < c1['low']:
                fvgs.append({
                    "type": "bearish_fvg",
                    "top": c1['low'],
                    "bottom": c3['high'],
                    "index": c2['index'],
                    "status": "unmitigated"
                })
                
        # In a real engine, we'd loop backward to update 'status' based on subsequent price action
        return fvgs
