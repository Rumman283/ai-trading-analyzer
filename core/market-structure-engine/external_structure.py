from swing_detector import SwingDetector
from trend_classifier import TrendClassifier

class ExternalStructure:
    def __init__(self):
        # External structure uses a larger swing length (e.g. 7) to capture major structural points
        self.swing_detector = SwingDetector(swing_length=6)
        self.trend_classifier = TrendClassifier()
        
    def analyze(self, candles):
        swings = self.swing_detector.detect_swings(candles)
        trend = self.trend_classifier.classify(swings)
        return {
            "trend": trend,
            "swings": swings
        }
