import cv2
import numpy as np

class ColorDetector:
    def __init__(self):
        # Default ranges for Green (Bullish) and Red (Bearish)
        # Note: In a production app, these should be dynamically sampled or configured per theme
        self.bullish_lower = np.array([35, 50, 50])
        self.bullish_upper = np.array([85, 255, 255])
        
        self.bearish_lower1 = np.array([0, 50, 50])
        self.bearish_upper1 = np.array([10, 255, 255])
        self.bearish_lower2 = np.array([170, 50, 50])
        self.bearish_upper2 = np.array([180, 255, 255])

    def get_color_masks(self, hsv_image):
        # Bullish mask
        bullish_mask = cv2.inRange(hsv_image, self.bullish_lower, self.bullish_upper)
        
        # Bearish mask (Red wraps around Hue 0 and 180)
        mask1 = cv2.inRange(hsv_image, self.bearish_lower1, self.bearish_upper1)
        mask2 = cv2.inRange(hsv_image, self.bearish_lower2, self.bearish_upper2)
        bearish_mask = cv2.bitwise_or(mask1, mask2)
        
        return bullish_mask, bearish_mask
