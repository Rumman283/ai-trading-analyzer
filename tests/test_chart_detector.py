import unittest
import numpy as np
import cv2

# Mock imports based on path assuming run from root via pytest
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '../vision/chart-detector'))

from candle_detector import CandleDetector
from wick_detector import WickDetector
from body_detector import BodyDetector
from axis_detector import AxisDetector

class TestChartDetector(unittest.TestCase):
    def setUp(self):
        self.candle_det = CandleDetector()
        self.wick_det = WickDetector()
        self.body_det = BodyDetector()
        self.axis_det = AxisDetector()
        
    def test_candle_detector_merging(self):
        bodies = [{"x": 100, "y": 200, "w": 20, "h": 50, "center_x": 110, "top": 200, "bottom": 250}]
        wicks = [{"x": 109, "y": 180, "w": 2, "h": 100, "center_x": 110, "top": 180, "bottom": 280}]
        
        candles = self.candle_det.merge_to_candles(bodies, wicks, "bullish")
        self.assertEqual(len(candles), 1)
        self.assertEqual(candles[0]["wickTop"], 180)
        self.assertEqual(candles[0]["wickBottom"], 280)
        self.assertEqual(candles[0]["color"], "bullish")
        
    def test_body_validator(self):
        # valid body
        self.assertTrue(self.body_det.validator.is_valid_body(10, 10, 15, 40))
        # invalid body (too wide, like a crosshair horizontal line)
        self.assertFalse(self.body_det.validator.is_valid_body(10, 10, 100, 5))
        
    def test_axis_detector_boundary(self):
        mock_img = np.zeros((1000, 1920, 3), dtype=np.uint8)
        cx, cy, cw, ch = self.axis_det.detect_chart_boundary(mock_img)
        self.assertEqual(cx, 0)
        self.assertEqual(cy, 0)
        self.assertTrue(cw > 1500)
        self.assertTrue(ch > 800)

if __name__ == '__main__':
    unittest.main()
