from fractal_detector import FractalDetector

class PivotDetector:
    def __init__(self, swing_length=3):
        self.fractal_detector = FractalDetector(left_bars=swing_length, right_bars=swing_length)
        
    def find_pivots(self, candles):
        pivots = []
        # We can't detect pivots for the absolute latest candles based on swing_length
        # as we need right_bars to confirm it.
        
        for i in range(len(candles)):
            if self.fractal_detector.is_bullish_fractal(candles, i):
                pivots.append({
                    "index": i,
                    "type": "low",
                    "price": candles[i]['low'],
                    "timestamp": candles[i].get("timestamp", i)
                })
            elif self.fractal_detector.is_bearish_fractal(candles, i):
                pivots.append({
                    "index": i,
                    "type": "high",
                    "price": candles[i]['high'],
                    "timestamp": candles[i].get("timestamp", i)
                })
                
        return pivots
