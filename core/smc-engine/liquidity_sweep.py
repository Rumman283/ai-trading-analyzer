class LiquiditySweepDetector:
    def detect(self, candles, liquidity_map):
        sweeps = []
        # A sweep occurs when price pierces a liquidity pool (EQH/EQL or old High/Low) 
        # but fails to close beyond it, leaving a long wick.
        
        if not candles or not liquidity_map:
            return sweeps
            
        latest_candle = candles[-1]
        
        for pool in liquidity_map:
            if pool['type'] in ['equal_highs', 'recent_high']:
                # Buy-side Liquidity Sweep
                if latest_candle['high'] > pool['price'] and latest_candle['close'] < pool['price']:
                    sweeps.append({
                        "type": "buy_side_sweep",
                        "swept_level": pool['price'],
                        "index": latest_candle['index']
                    })
            elif pool['type'] in ['equal_lows', 'recent_low']:
                # Sell-side Liquidity Sweep
                if latest_candle['low'] < pool['price'] and latest_candle['close'] > pool['price']:
                    sweeps.append({
                        "type": "sell_side_sweep",
                        "swept_level": pool['price'],
                        "index": latest_candle['index']
                    })
                    
        return sweeps
