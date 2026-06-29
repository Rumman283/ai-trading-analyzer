import cv2
import numpy as np

class AxisDetector:
    def detect_chart_boundary(self, image):
        # Usually, axes are at the right and bottom edges with text
        # To find the chart boundary, we look for the main dominant uniform region
        # Or, we can use edge density (axes have high density due to text)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        height, width = gray.shape
        
        # Simple heuristic for dynamic boundaries:
        # Assuming right 10-15% is Y-axis, bottom 10% is X-axis
        # In a fully robust engine, we project edges horizontally and vertically
        
        v_projection = np.sum(cv2.Canny(gray, 50, 150), axis=0)
        h_projection = np.sum(cv2.Canny(gray, 50, 150), axis=1)
        
        # Find where edge density drops (transition from chart to axis)
        # For simplicity, returning approximated dynamic box based on standard trading platforms
        
        chart_x = 0
        chart_y = 0
        chart_w = int(width * 0.90)  # Exclude right Y-axis
        chart_h = int(height * 0.92) # Exclude bottom X-axis
        
        return (chart_x, chart_y, chart_w, chart_h)
