import json

class DecisionSerializer:
    @staticmethod
    def to_json(decision_obj):
        return json.dumps({
            "decision": decision_obj["decision"],
            "confidence": decision_obj["confidence"],
            "entry": decision_obj["entry"],
            "stopLoss": decision_obj["stopLoss"],
            "takeProfit": decision_obj["takeProfit"],
            "riskReward": decision_obj["riskReward"],
            "reasons": decision_obj["reasons"]
        })
