from region_validator import RegionValidator

class CandleDetector:
    def __init__(self):
        self.validator = RegionValidator()

    def merge_to_candles(self, bodies, wicks, color_label):
        candles = []
        
        for body in bodies:
            # Default wick is just the body
            best_wick = {
                "top": body["top"],
                "bottom": body["bottom"]
            }
            
            # Find matching wick
            for wick in wicks:
                if self.validator.is_valid_wick(wick["x"], wick["y"], wick["w"], wick["h"], body["x"], body["w"]):
                    # Expand the wick boundaries
                    best_wick["top"] = min(best_wick["top"], wick["top"])
                    best_wick["bottom"] = max(best_wick["bottom"], wick["bottom"])
            
            candles.append({
                "x": body["center_x"],
                "bodyTop": body["top"],
                "bodyBottom": body["bottom"],
                "wickTop": best_wick["top"],
                "wickBottom": best_wick["bottom"],
                "color": color_label
            })
            
        return candles
