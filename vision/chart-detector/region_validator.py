import cv2

class RegionValidator:
    def is_valid_body(self, x, y, w, h):
        # A candlestick body must be vertical or square, not wide horizontal (e.g. crosshair)
        if w > h * 2.5: return False
        
        # Area filters out tiny noise and massive popups
        area = w * h
        if area < 10 or area > 10000: return False
        
        return True
        
    def is_valid_wick(self, x, y, w, h, body_x, body_w):
        # Wick must be very thin and vertically aligned with the body center
        if w > body_w * 0.8: return False
        
        body_center_x = body_x + (body_w / 2)
        wick_center_x = x + (w / 2)
        
        # Check alignment
        if abs(body_center_x - wick_center_x) > body_w * 0.6: return False
        
        return True
