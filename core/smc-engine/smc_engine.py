from order_block import OrderBlockDetector
from breaker_block import BreakerBlockDetector
from mitigation_block import MitigationBlockDetector
from fair_value_gap import FairValueGapDetector
from liquidity_sweep import LiquiditySweepDetector
from inducement import InducementDetector
from premium_discount import PremiumDiscount
from displacement import DisplacementDetector
from institutional_bias import InstitutionalBias
from confluence import ConfluenceEngine

class SMCEngine:
    def __init__(self):
        self.ob = OrderBlockDetector()
        self.breaker = BreakerBlockDetector()
        self.mitigation = MitigationBlockDetector()
        self.fvg = FairValueGapDetector()
        self.sweep = LiquiditySweepDetector()
        self.inducement = InducementDetector()
        self.pd = PremiumDiscount()
        self.displacement = DisplacementDetector()
        self.bias = InstitutionalBias()
        self.confluence = ConfluenceEngine()
        
    def analyze(self, candles, ms_state):
        if not candles or not ms_state:
            return {}
            
        swings = ms_state.get('swings', [])
        liquidity_map = ms_state.get('liquidity', [])
        
        # Core detections
        obs = self.ob.detect(candles, ms_state)
        breakers = self.breaker.detect(obs, ms_state)
        mitigations = self.mitigation.detect(swings)
        fvgs = self.fvg.detect(candles)
        sweeps = self.sweep.detect(candles, liquidity_map)
        inducements = self.inducement.detect(swings)
        displacements = self.displacement.detect(candles)
        
        # PD Zones
        highest = max([s['price'] for s in swings[-5:]]) if swings else candles[-1]['high']
        lowest = min([s['price'] for s in swings[-5:]]) if swings else candles[-1]['low']
        pd_zones = self.pd.calculate(candles[-1]['close'], highest, lowest)
        
        # Synthesis
        current_bias = self.bias.evaluate(ms_state, fvgs, obs)
        confidence = self.confluence.score(current_bias, pd_zones, sweeps, displacements)
        
        return {
            "bias": current_bias,
            "orderBlocks": obs,
            "breakerBlocks": breakers,
            "mitigation": mitigations,
            "fvg": fvgs,
            "liquiditySweeps": sweeps,
            "inducements": inducements,
            "pdZones": pd_zones,
            "displacements": displacements,
            "confidence": confidence
        }
