import json

class SMCSerializer:
    @staticmethod
    def to_json(smc_state):
        # Cleans up SMC output
        return json.dumps({
            "bias": smc_state.get("bias", "neutral"),
            "orderBlocks": smc_state.get("orderBlocks", [])[-3:],
            "breakerBlocks": smc_state.get("breakerBlocks", [])[-2:],
            "mitigation": smc_state.get("mitigation", [])[-2:],
            "fvg": smc_state.get("fvg", [])[-3:],
            "liquidity": smc_state.get("liquiditySweeps", [])[-3:],
            "premium": smc_state.get("pdZones", {}).get("premium", False),
            "discount": smc_state.get("pdZones", {}).get("discount", False),
            "equilibrium": round(smc_state.get("pdZones", {}).get("equilibrium", 0), 2),
            "confidence": smc_state.get("confidence", 50)
        })
