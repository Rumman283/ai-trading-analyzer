import json

class Serializer:
    @staticmethod
    def to_json(history_list):
        # Cleans up the output to strict formatting before sending over network or to AI
        clean_list = []
        for c in history_list:
            clean_list.append({
                "index": c["index"],
                "open": c["open"],
                "high": c["high"],
                "low": c["low"],
                "close": c["close"],
                "bullish": c["bullish"],
                "doji": c["is_doji"],
                "pinBar": c["is_pin_bar"],
                "marubozu": c["is_marubozu"],
                "bodyPercent": round(c["body_percent"], 2)
            })
        return json.dumps(clean_list)
