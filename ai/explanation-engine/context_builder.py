import json

class ContextBuilder:
    def build(self, decision_json, ms_json, smc_json, ind_json, mtf_json):
        # We aggressively strip the JSON down to the absolute bare minimum
        # to save API tokens and prevent confusing the LLM.
        
        context = {
            "Decision_Engine_Verdict": decision_json.get("decision"),
            "Confidence": decision_json.get("confidence"),
            "Trade_Parameters": {
                "entry": decision_json.get("entry"),
                "stopLoss": decision_json.get("stopLoss"),
                "takeProfit": decision_json.get("takeProfit"),
                "riskReward": decision_json.get("riskReward"),
            },
            "Primary_Reasons": decision_json.get("reasons", []),
            "Market_Structure": {
                "Internal_Trend": ms_json.get("internalTrend"),
                "External_Trend": ms_json.get("externalTrend"),
            },
            "Smart_Money_Concepts": {
                "Bias": smc_json.get("bias"),
                "Order_Blocks": len(smc_json.get("orderBlocks", [])),
                "FVG": len(smc_json.get("fvg", [])),
                "Liquidity_Sweeps": len(smc_json.get("liquidity", []))
            },
            "Multi_Timeframe": {
                "Alignment": mtf_json.get("alignmentState"),
                "Conflict": mtf_json.get("conflict")
            }
        }
        
        return json.dumps(context)
