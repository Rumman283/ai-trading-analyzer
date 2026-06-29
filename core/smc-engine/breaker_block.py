class BreakerBlockDetector:
    def detect(self, order_blocks, market_structure):
        breaker_blocks = []
        # A Breaker Block is a failed Order Block. Price breaks through it violently.
        # It then acts as flipped support/resistance.
        
        if not market_structure or "swings" not in market_structure:
            return breaker_blocks
            
        # Simplified logic: If we have an OB, and price closed significantly past its opposite end
        for ob in order_blocks:
            # If a bearish OB gets broken above
            if ob['type'] == 'bearish_ob' and ob['mitigated']:
                breaker_blocks.append({
                    "type": "bullish_breaker",
                    "top": ob['top'],
                    "bottom": ob['bottom'],
                    "index": ob['index']
                })
            # If a bullish OB gets broken below
            elif ob['type'] == 'bullish_ob' and ob['mitigated']:
                breaker_blocks.append({
                    "type": "bearish_breaker",
                    "top": ob['top'],
                    "bottom": ob['bottom'],
                    "index": ob['index']
                })
                
        return breaker_blocks
