import json

class MSSerializer:
    @staticmethod
    def to_json(result_dict):
        # We only output the most critical elements to avoid exploding the JSON payload size for AI
        clean_swings = [{"index": s["index"], "type": s["type"], "price": round(s["price"], 2)} for s in result_dict["swings"][-10:]]
        clean_bos = [{"index": b["index"], "type": b["type"], "price": round(b["broken_level"], 2)} for b in result_dict["bos"][-5:]]
        clean_choch = [{"index": c["index"], "type": c["type"], "price": round(c["broken_level"], 2)} for c in result_dict["choch"][-3:]]
        
        output = {
            "trend": result_dict["externalTrend"],
            "internalTrend": result_dict["internalTrend"],
            "externalTrend": result_dict["externalTrend"],
            "bos": clean_bos,
            "choch": clean_choch,
            "swings": clean_swings,
            "liquidity": result_dict["liquidity"],
            "confidence": result_dict["confidence"]
        }
        return json.dumps(output)
