class OrderBlockDetector:
    def detect(self, candles, market_structure):
        order_blocks = []
        # An order block (OB) is traditionally the last down candle before a strong up move (Bullish OB)
        # or the last up candle before a strong down move (Bearish OB).
        
        # In a real implementation, we would look for displacement after the candle.
        if len(candles) < 3:
            return order_blocks
            
        for i in range(1, len(candles) - 1):
            curr = candles[i]
            prev = candles[i-1]
            next_c = candles[i+1]
            
            # Bullish OB (Last bearish candle before a strong bullish push)
            if not curr['bullish'] and next_c['bullish'] and next_c['range'] > curr['range'] * 1.5:
                order_blocks.append({
                    "type": "bullish_ob",
                    "top": curr['high'],
                    "bottom": curr['low'],
                    "index": curr['index'],
                    "mitigated": False
                })
                
            # Bearish OB (Last bullish candle before a strong bearish push)
            elif curr['bullish'] and not next_c['bullish'] and next_c['range'] > curr['range'] * 1.5:
                order_blocks.append({
                    "type": "bearish_ob",
                    "top": curr['high'],
                    "bottom": curr['low'],
                    "index": curr['index'],
                    "mitigated": False
                })
                
        return order_blocks
