import cv2
from region_validator import RegionValidator

class WickDetector:
    def __init__(self):
        self.validator = RegionValidator()

    def find_wicks(self, mask):
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        wicks = []
        
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            # Basic wick validation, further validated against bodies later
            if w < h: # wicks are tall
                wicks.append({
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                    "center_x": x + (w // 2),
                    "top": y,
                    "bottom": y + h
                })
        return wicks
