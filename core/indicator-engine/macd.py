import numpy as np
from ema import EMACalculator

class MACDCalculator:
    def __init__(self):
        self.ema_calc = EMACalculator()
        
    def calculate(self, close_prices, fast=12, slow=26, signal=9):
        res = {"macd": None, "signal": None, "hist": None, "cross": "none"}
        if len(close_prices) < slow + signal:
            return res
            
        prices = np.array(close_prices, dtype=float)
        
        # Calculate Fast EMA
        alpha_fast = 2 / (fast + 1)
        fast_ema = [np.mean(prices[:fast])]
        for price in prices[fast:]:
            fast_ema.append((price - fast_ema[-1]) * alpha_fast + fast_ema[-1])
            
        # Calculate Slow EMA
        alpha_slow = 2 / (slow + 1)
        slow_ema = [np.mean(prices[:slow])]
        for price in prices[slow:]:
            slow_ema.append((price - slow_ema[-1]) * alpha_slow + slow_ema[-1])
            
        # Align lengths
        min_len = min(len(fast_ema), len(slow_ema))
        fast_ema = fast_ema[-min_len:]
        slow_ema = slow_ema[-min_len:]
        
        macd_line = np.array(fast_ema) - np.array(slow_ema)
        
        if len(macd_line) < signal:
            return res
            
        # Signal Line (EMA of MACD line)
        alpha_sig = 2 / (signal + 1)
        sig_ema = [np.mean(macd_line[:signal])]
        for val in macd_line[signal:]:
            sig_ema.append((val - sig_ema[-1]) * alpha_sig + sig_ema[-1])
            
        current_macd = macd_line[-1]
        current_signal = sig_ema[-1]
        current_hist = current_macd - current_signal
        
        cross_state = "bullish" if current_macd > current_signal else "bearish"
        
        return {
            "macd": round(current_macd, 4),
            "signal": round(current_signal, 4),
            "hist": round(current_hist, 4),
            "cross": cross_state
        }
