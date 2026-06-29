import json

class MTFSerializer:
    @staticmethod
    def to_json(overall_bias, alignment_state, alignment_score, conflict, tf_data):
        return json.dumps({
            "overallBias": overall_bias,
            "alignmentState": alignment_state,
            "alignmentScore": alignment_score,
            "conflict": conflict,
            "timeframes": {
                "15m": tf_data['15m'],
                "5m": tf_data['5m'],
                "1m": tf_data['1m']
            }
        })
