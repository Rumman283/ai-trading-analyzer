import cv2
import numpy as np

class EdgeDetector:
    def detect_edges(self, gray_image):
        # Adaptive thresholding or Canny to find sharp changes
        edges = cv2.Canny(gray_image, 50, 150)
        return edges

    def isolate_vertical_lines(self, edges):
        # Use a vertical kernel to isolate vertical wicks
        vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 5))
        vertical_lines = cv2.morphologyEx(edges, cv2.MORPH_OPEN, vertical_kernel)
        return vertical_lines
