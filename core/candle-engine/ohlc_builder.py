from candle_parser import CandleParser
from validator import OHLCValidator
from history_buffer import HistoryBuffer
from smoothing import Smoothing

class OHLCBuilder:
    def __init__(self):
        self.parser = CandleParser()
        self.validator = OHLCValidator()
        self.history = HistoryBuffer(max_size=500)
        self.smoother = Smoothing()
        
    def calculate_properties(self, candle):
        total_range = candle["high"] - candle["low"]
        body_range = abs(candle["open"] - candle["close"])
        
        if total_range == 0: total_range = 1 # Prevent division by zero
        
        candle["range"] = total_range
        candle["body_percent"] = (body_range / total_range) * 100
        
        if candle["bullish"]:
            upper_wick = candle["high"] - candle["close"]
            lower_wick = candle["open"] - candle["low"]
        else:
            upper_wick = candle["high"] - candle["open"]
            lower_wick = candle["close"] - candle["low"]
            
        candle["upper_wick_percent"] = (upper_wick / total_range) * 100
        candle["lower_wick_percent"] = (lower_wick / total_range) * 100
        
        # Detect Shapes
        candle["is_doji"] = candle["body_percent"] < 5
        candle["is_marubozu"] = candle["body_percent"] > 90
        candle["is_pin_bar"] = (candle["lower_wick_percent"] > 66 or candle["upper_wick_percent"] > 66) and candle["body_percent"] < 25
        
        return candle

    def process_vision_candles(self, raw_candles):
        for raw in raw_candles:
            ohlc = self.parser.parse(raw)
            if self.validator.is_valid(ohlc):
                smoothed = self.smoother.smooth(ohlc)
                enriched = self.calculate_properties(smoothed)
                self.history.add_or_update(enriched)
                
        return self.history.get_all()
