from pivot_detector import PivotDetector

class SwingDetector:
    def __init__(self, swing_length=5):
        self.pivot_detector = PivotDetector(swing_length=swing_length)
        
    def detect_swings(self, candles):
        pivots = self.pivot_detector.find_pivots(candles)
        
        swings = []
        last_high = None
        last_low = None
        
        for p in pivots:
            swing_point = {
                "index": p["index"],
                "price": p["price"],
                "type": "unknown"
            }
            
            if p["type"] == "high":
                if last_high is None or p["price"] > last_high:
                    swing_point["type"] = "HH" # Higher High
                else:
                    swing_point["type"] = "LH" # Lower High
                last_high = p["price"]
                
            elif p["type"] == "low":
                if last_low is None or p["price"] > last_low:
                    swing_point["type"] = "HL" # Higher Low
                else:
                    swing_point["type"] = "LL" # Lower Low
                last_low = p["price"]
                
            swings.append(swing_point)
            
        return swings
