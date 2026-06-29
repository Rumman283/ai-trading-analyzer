class MitigationBlockDetector:
    def detect(self, swings):
        mitigation_blocks = []
        # Mitigation block is similar to a breaker, but price fails to make a higher high (or lower low)
        # before breaking the previous structure.
        
        if len(swings) < 4:
            return mitigation_blocks
            
        for i in range(3, len(swings)):
            s1 = swings[i-3]
            s2 = swings[i-2]
            s3 = swings[i-1]
            s4 = swings[i]
            
            # Bearish Mitigation: High -> Low -> Lower High -> Lower Low
            if s1['type'] == 'HH' and s2['type'] == 'HL' and s3['type'] == 'LH' and s4['type'] == 'LL':
                mitigation_blocks.append({
                    "type": "bearish_mitigation",
                    "price_level": s2['price'], # The HL that got broken
                    "index": s4['index']
                })
                
            # Bullish Mitigation: Low -> High -> Higher Low -> Higher High
            elif s1['type'] == 'LL' and s2['type'] == 'LH' and s3['type'] == 'HL' and s4['type'] == 'HH':
                mitigation_blocks.append({
                    "type": "bullish_mitigation",
                    "price_level": s2['price'], # The LH that got broken
                    "index": s4['index']
                })
                
        return mitigation_blocks
