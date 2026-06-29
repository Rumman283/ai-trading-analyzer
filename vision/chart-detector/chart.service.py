import cv2
import json
from utils import load_image, Benchmark
from axis_detector import AxisDetector
from grid_detector import GridDetector
from color_detector import ColorDetector
from edge_detector import EdgeDetector
from body_detector import BodyDetector
from wick_detector import WickDetector
from candle_detector import CandleDetector

class ChartService:
    def __init__(self):
        self.axis = AxisDetector()
        self.grid = GridDetector()
        self.color = ColorDetector()
        self.edge = EdgeDetector()
        self.body = BodyDetector()
        self.wick = WickDetector()
        self.candle = CandleDetector()
        
    def process_frame(self, image_buffer, enable_debug=False):
        bench = Benchmark()
        
        # 1. Load image
        img = load_image(image_buffer)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 2. Extract Chart Region
        cx, cy, cw, ch = self.axis.detect_chart_boundary(img)
        roi_hsv = hsv[cy:cy+ch, cx:cx+cw]
        roi_gray = gray[cy:cy+ch, cx:cx+cw]
        
        # 3. Colors & Masking
        bull_mask, bear_mask = self.color.get_color_masks(roi_hsv)
        
        # 4. Remove grid noise
        bull_mask = self.grid.remove_grid(bull_mask)
        bear_mask = self.grid.remove_grid(bear_mask)
        
        # 5. Edges & Wicks
        edges = self.edge.detect_edges(roi_gray)
        vert_lines = self.edge.isolate_vertical_lines(edges)
        all_wicks = self.wick.find_wicks(vert_lines)
        
        # 6. Bodies
        bull_bodies = self.body.find_bodies(bull_mask)
        bear_bodies = self.body.find_bodies(bear_mask)
        
        # 7. Merge to Candles
        bull_candles = self.candle.merge_to_candles(bull_bodies, all_wicks, "bullish")
        bear_candles = self.candle.merge_to_candles(bear_bodies, all_wicks, "bearish")
        
        # Combine and sort by X
        all_candles = bull_candles + bear_candles
        all_candles.sort(key=lambda c: c['x'])
        
        # Assign IDs
        for i, c in enumerate(all_candles):
            c['id'] = i + 1
            # Adjust to original image coordinates
            c['x'] += cx
            c['bodyTop'] += cy
            c['bodyBottom'] += cy
            c['wickTop'] += cy
            c['wickBottom'] += cy
            
        latency = bench.end()
        
        if enable_debug:
            self._draw_debug(img, all_candles, cx, cy, cw, ch)
            
        return {
            "candles": all_candles,
            "metrics": {
                "latency_ms": latency,
                "fps": 1000 / latency if latency > 0 else 0,
                "candle_count": len(all_candles)
            }
        }
        
    def _draw_debug(self, img, candles, cx, cy, cw, ch):
        cv2.rectangle(img, (cx, cy), (cx+cw, cy+ch), (255, 255, 0), 2)
        for c in candles:
            color = (0, 255, 0) if c['color'] == 'bullish' else (0, 0, 255)
            # Draw wick
            cv2.line(img, (c['x'], c['wickTop']), (c['x'], c['wickBottom']), color, 1)
            # Draw body
            cv2.rectangle(img, (c['x'] - 2, c['bodyTop']), (c['x'] + 2, c['bodyBottom']), color, -1)
        
        cv2.imwrite("debug_chart.jpg", img)

# Expose singleton
chart_service = ChartService()

if __name__ == "__main__":
    # Simple self-test entrypoint
    import sys
    print("Testing Chart Detection Engine via self-test.")
