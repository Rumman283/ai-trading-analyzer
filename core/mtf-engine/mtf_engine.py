from aggregator import MTFAggregator
from alignment import AlignmentEngine
from bias import HigherTimeframeBias
from conflict import ConflictDetector
from mtf_validator import MTFValidator

class MTFEngine:
    def __init__(self):
        self.aggregator = MTFAggregator()
        self.alignment = AlignmentEngine()
        self.bias = HigherTimeframeBias()
        self.conflict = ConflictDetector()
        self.validator = MTFValidator()
        
    def analyze(self, mtf_payload):
        if not self.validator.validate(mtf_payload):
            return {}
            
        # 1. Aggregate Timeframes
        aggregated = {
            '1m': self.aggregator.aggregate(mtf_payload['1m']),
            '5m': self.aggregator.aggregate(mtf_payload['5m']),
            '15m': self.aggregator.aggregate(mtf_payload['15m'])
        }
        
        # 2. Evaluate Alignment
        alignment_state, alignment_score = self.alignment.evaluate(aggregated)
        
        # 3. Determine Bias
        overall_bias = self.bias.determine(aggregated)
        
        # 4. Check Conflict
        is_conflict = self.conflict.check(aggregated)
        
        return {
            "overallBias": overall_bias,
            "alignmentState": alignment_state,
            "alignmentScore": alignment_score,
            "conflict": is_conflict,
            "timeframes": aggregated
        }
