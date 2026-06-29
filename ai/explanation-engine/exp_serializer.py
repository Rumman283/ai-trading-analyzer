import json

class ExplanationSerializer:
    @staticmethod
    def to_json(final_obj):
        return json.dumps(final_obj)
