import cv2
import numpy as np

class GridDetector:
    def remove_grid(self, mask):
        # Detects and removes long continuous horizontal and vertical lines (Grid/Crosshair)
        # Horizontal lines
        h_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (50, 1))
        h_lines = cv2.morphologyEx(mask, cv2.MORPH_OPEN, h_kernel)
        
        # Vertical lines
        v_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 50))
        v_lines = cv2.morphologyEx(mask, cv2.MORPH_OPEN, v_kernel)
        
        grid = cv2.bitwise_or(h_lines, v_lines)
        
        # Subtract grid from mask
        clean_mask = cv2.bitwise_and(mask, cv2.bitwise_not(grid))
        return clean_mask
