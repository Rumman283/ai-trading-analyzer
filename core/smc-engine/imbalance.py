# Conceptually similar to FVG, but Imbalance is purely the mathematical gap.
class ImbalanceDetector:
    def detect(self, candles):
        imbalances = []
        if len(candles) < 3:
            return imbalances
            
        for i in range(2, len(candles)):
            c1 = candles[i-2]
            c3 = candles[i]
            
            if c3['low'] > c1['high']:
                imbalances.append({
                    "gap_size": c3['low'] - c1['high'],
                    "index": candles[i-1]['index']
                })
            elif c3['high'] < c1['low']:
                imbalances.append({
                    "gap_size": c1['low'] - c3['high'],
                    "index": candles[i-1]['index']
                })
        return imbalances
