import cv2
from region_validator import RegionValidator

class BodyDetector:
    def __init__(self):
        self.validator = RegionValidator()

    def find_bodies(self, mask):
        # Find contours on the color mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        bodies = []
        
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            if self.validator.is_valid_body(x, y, w, h):
                bodies.append({
                    "x": x,
                    "y": y,
                    "w": w,
                    "h": h,
                    "center_x": x + (w // 2),
                    "top": y,
                    "bottom": y + h
                })
                
        # Sort left to right
        return sorted(bodies, key=lambda b: b['center_x'])
