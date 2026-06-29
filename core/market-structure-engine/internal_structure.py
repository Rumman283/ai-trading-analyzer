from swing_detector import SwingDetector
from trend_classifier import TrendClassifier

class InternalStructure:
    def __init__(self):
        # Internal structure uses a smaller swing length (e.g. 3) to capture minor pullbacks
        self.swing_detector = SwingDetector(swing_length=2)
        self.trend_classifier = TrendClassifier()
        
    def analyze(self, candles):
        swings = self.swing_detector.detect_swings(candles)
        trend = self.trend_classifier.classify(swings)
        return {
            "trend": trend,
            "swings": swings
        }
