import json

class IndicatorSerializer:
    @staticmethod
    def to_json(data):
        return json.dumps({
            "ema": data.get("ema", {}),
            "sma": data.get("sma", {}),
            "rsi": data.get("rsi", {}),
            "macd": data.get("macd", {}),
            "atr": data.get("atr", {}),
            "adx": data.get("adx", {}),
            "vwap": data.get("vwap", {}),
            "bollinger": data.get("bollinger", {}),
            "volume": data.get("volume", {}),
            "volatility": data.get("volatility", {}),
            "momentum": data.get("momentum", {}),
            "trendStrength": data.get("trendStrength", {}),
            "signals": data.get("cross_signals", [])
        })
