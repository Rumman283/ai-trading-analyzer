class FractalDetector:
    """
    Detects classic fractals (e.g., Williams Fractals).
    A bullish fractal (pivot low) occurs when there is a low point surrounded by higher lows.
    """
    def __init__(self, left_bars=2, right_bars=2):
        self.left_bars = left_bars
        self.right_bars = right_bars

    def is_bullish_fractal(self, candles, index):
        if index < self.left_bars or index > len(candles) - 1 - self.right_bars:
            return False
            
        center_low = candles[index]['low']
        
        # Check left
        for i in range(1, self.left_bars + 1):
            if candles[index - i]['low'] <= center_low:
                return False
                
        # Check right
        for i in range(1, self.right_bars + 1):
            if candles[index + i]['low'] <= center_low:
                return False
                
        return True

    def is_bearish_fractal(self, candles, index):
        if index < self.left_bars or index > len(candles) - 1 - self.right_bars:
            return False
            
        center_high = candles[index]['high']
        
        # Check left
        for i in range(1, self.left_bars + 1):
            if candles[index - i]['high'] >= center_high:
                return False
                
        # Check right
        for i in range(1, self.right_bars + 1):
            if candles[index + i]['high'] >= center_high:
                return False
                
        return True
