from ema import EMACalculator
from sma import SMACalculator
from rsi import RSICalculator
from macd import MACDCalculator
from atr import ATRCalculator
from adx import ADXCalculator
from vwap import VWAPCalculator
from bollinger import BollingerCalculator
from volume import VolumeCalculator
from volatility import VolatilityCalculator
from momentum import MomentumCalculator
from trend_strength import TrendStrength
from ind_validator import IndicatorValidator

class IndicatorEngine:
    def __init__(self):
        self.ema = EMACalculator()
        self.sma = SMACalculator()
        self.rsi = RSICalculator()
        self.macd = MACDCalculator()
        self.atr = ATRCalculator()
        self.adx = ADXCalculator()
        self.vwap = VWAPCalculator()
        self.bb = BollingerCalculator()
        self.vol = VolumeCalculator()
        self.volatility = VolatilityCalculator()
        self.momentum = MomentumCalculator()
        self.trend = TrendStrength()
        self.validator = IndicatorValidator()
        
    def calculate_all(self, history_candles):
        close_prices = [c['close'] for c in history_candles]
        
        if not self.validator.validate(close_prices):
            return {}
            
        ema_data = self.ema.calculate(close_prices)
        sma_data = self.sma.calculate(close_prices)
        rsi_data = self.rsi.calculate(close_prices)
        macd_data = self.macd.calculate(close_prices)
        atr_data = self.atr.calculate(history_candles)
        adx_data = self.adx.calculate(history_candles)
        vwap_data = self.vwap.calculate(history_candles)
        bb_data = self.bb.calculate(close_prices)
        vol_data = self.vol.calculate(history_candles)
        
        volatility_data = self.volatility.score(history_candles, close_prices)
        momentum_data = self.momentum.score(rsi_data, macd_data)
        trend_data = self.trend.evaluate(ema_data, adx_data)
        
        # Detect crosses
        signals = []
        signals.extend(self.ema.detect_crosses(ema_data))
        if macd_data.get('cross') != 'none':
            signals.append({"type": f"macd_{macd_data['cross']}_cross"})
        if rsi_data.get('state') != 'neutral':
            signals.append({"type": f"rsi_{rsi_data['state']}"})
        signals.append({"type": volatility_data['state']})
            
        return {
            "ema": ema_data,
            "sma": sma_data,
            "rsi": rsi_data,
            "macd": macd_data,
            "atr": atr_data,
            "adx": adx_data,
            "vwap": vwap_data,
            "bollinger": bb_data,
            "volume": vol_data,
            "volatility": volatility_data,
            "momentum": momentum_data,
            "trendStrength": trend_data,
            "cross_signals": signals
        }
