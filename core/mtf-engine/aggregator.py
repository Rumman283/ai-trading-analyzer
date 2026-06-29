class MTFAggregator:
    def aggregate(self, tf_data):
        """
        Extracts only the required fields from the heavy MS, SMC, and Indicator payloads
        for a specific timeframe to keep the MTF logic fast and lean.
        """
        ms = tf_data.get('market_structure', {})
        smc = tf_data.get('smc', {})
        ind = tf_data.get('indicators', {})
        
        # Determine EMA Alignment (e.g. 9 > 20 > 50)
        ema = ind.get('ema', {})
        ema_aligned_bullish = False
        ema_aligned_bearish = False
        
        if all(k in ema for k in ['ema_9', 'ema_20', 'ema_50']) and None not in [ema['ema_9'], ema['ema_20'], ema['ema_50']]:
            ema_aligned_bullish = ema['ema_9'] > ema['ema_20'] > ema['ema_50']
            ema_aligned_bearish = ema['ema_9'] < ema['ema_20'] < ema['ema_50']
            
        return {
            "trend": ms.get("externalTrend", "neutral"),
            "structure": ms.get("internalTrend", "neutral"),
            "bias": smc.get("bias", "neutral"),
            "smc_confidence": smc.get("confidence", 50),
            "ema_bullish": ema_aligned_bullish,
            "ema_bearish": ema_aligned_bearish,
            "rsi": ind.get("rsi", {}).get("rsi_14", 50),
            "macd_hist": ind.get("macd", {}).get("hist", 0),
            "atr": ind.get("atr", {}).get("atr_14", 0)
        }
