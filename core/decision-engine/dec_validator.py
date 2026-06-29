class DecisionValidator:
    def validate_payload(self, payload):
        required_keys = ['ohlc', 'market_structure', 'smc', 'indicators', 'mtf']
        return all(k in payload for k in required_keys)
