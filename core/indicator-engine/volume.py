import numpy as np

class VolumeCalculator:
    def calculate(self, candles, period=20):
        if len(candles) < period:
            return {"volume_avg": None}
            
        # Since this is a Vision-based extractor, true volume is often unavailable.
        # We synthesize volume using candle range velocity if explicit 'volume' is missing.
        volumes = [c.get('volume', c['range']) for c in candles]
        
        avg_vol = np.mean(volumes[-period:])
        return {"volume_avg": round(avg_vol, 2)}
