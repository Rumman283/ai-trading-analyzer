from timeframe_manager import TimeframeManager

class MTFValidator:
    def __init__(self):
        self.tf_manager = TimeframeManager()
        
    def validate(self, input_data):
        if not self.tf_manager.validate_timeframes(input_data):
            return False
            
        for tf in ['1m', '5m', '15m']:
            # Must contain the three core payload keys per timeframe
            if not all(k in input_data[tf] for k in ['market_structure', 'smc', 'indicators']):
                return False
                
        return True
