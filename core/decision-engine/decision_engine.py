from confidence_engine import ConfidenceEngine
from filters import RiskFilters
from entry_engine import EntryEngine
from stoploss_engine import StopLossEngine
from takeprofit_engine import TakeProfitEngine
from risk_engine import RiskEngine
from dec_validator import DecisionValidator

class DecisionEngine:
    def __init__(self):
        self.confidence = ConfidenceEngine()
        self.filters = RiskFilters()
        self.entry = EntryEngine()
        self.sl = StopLossEngine()
        self.tp = TakeProfitEngine()
        self.risk = RiskEngine()
        self.validator = DecisionValidator()
        
    def analyze(self, payload):
        if not self.validator.validate_payload(payload):
            return {"decision": "NO TRADE", "confidence": 0, "entry": 0, "stopLoss": 0, "takeProfit": 0, "riskReward": 0, "reasons": ["Invalid Payload"]}
            
        ms = payload['market_structure']
        smc = payload['smc']
        ind = payload['indicators']
        mtf = payload['mtf']
        ohlc = payload['ohlc']
        
        current_price = ohlc[-1]['close'] if ohlc else 0
        
        # 1. Calculate base confidence and structural reasons
        conf_score, reasons = self.confidence.calculate(mtf, smc, ind)
        
        # 2. Hard Risk Filters (No Trade override)
        filter_failed, filter_reason = self.filters.evaluate(mtf, ind, smc, conf_score)
        
        if filter_failed:
            reasons.insert(0, filter_reason)
            return {
                "decision": "NO TRADE",
                "confidence": conf_score,
                "entry": 0,
                "stopLoss": 0,
                "takeProfit": 0,
                "riskReward": 0,
                "reasons": reasons
            }
            
        # 3. Valid Setup! Calculate Trade Parameters
        bias = mtf['overallBias'] # Confirmed by filter to match SMC bias
        decision = "UP" if bias == "bullish" else "DOWN"
        
        entry = self.entry.determine(bias, current_price, smc)
        sl = self.sl.determine(bias, entry, smc, ms)
        tp = self.tp.determine(bias, entry, smc, ms)
        rr = self.risk.calculate_rr(entry, sl, tp, bias)
        
        # Minimum RR Check
        if rr < 1.5:
            reasons.insert(0, f"Risk/Reward too low ({rr} < 1.5)")
            decision = "NO TRADE"
            
        return {
            "decision": decision,
            "confidence": conf_score,
            "entry": entry,
            "stopLoss": sl,
            "takeProfit": tp,
            "riskReward": rr,
            "reasons": reasons
        }
