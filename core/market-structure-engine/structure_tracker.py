from internal_structure import InternalStructure
from external_structure import ExternalStructure
from bos_detector import BOSDetector
from choch_detector import CHOCHDetector
from liquidity_mapper import LiquidityMapper
from ms_validator import MSValidator

class StructureTracker:
    def __init__(self):
        self.internal = InternalStructure()
        self.external = ExternalStructure()
        self.bos_detector = BOSDetector()
        self.choch_detector = CHOCHDetector()
        self.liquidity = LiquidityMapper()
        self.validator = MSValidator()
        
        self.last_state = None
        self.last_candle_index = -1
        
    def update(self, history_candles):
        if not history_candles:
            return None
            
        latest_index = history_candles[-1].get("index", 0)
        
        # Incremental optimization: if index hasn't changed, state is the same
        if latest_index == self.last_candle_index and self.last_state:
            return self.last_state
            
        # Analyze
        ext_res = self.external.analyze(history_candles)
        int_res = self.internal.analyze(history_candles)
        
        ext_swings = ext_res["swings"]
        int_swings = int_res["swings"]
        
        bos = self.bos_detector.detect_bos(ext_swings, history_candles)
        choch = self.choch_detector.detect_choch(ext_swings, history_candles)
        liquidity = self.liquidity.map_liquidity(ext_swings, int_swings)
        
        confidence = self.validator.score_confidence(
            ext_res["trend"], 
            int_res["trend"], 
            bos, 
            choch
        )
        
        self.last_state = {
            "externalTrend": ext_res["trend"],
            "internalTrend": int_res["trend"],
            "swings": ext_swings,
            "bos": bos,
            "choch": choch,
            "liquidity": liquidity,
            "confidence": confidence
        }
        
        self.last_candle_index = latest_index
        return self.last_state
