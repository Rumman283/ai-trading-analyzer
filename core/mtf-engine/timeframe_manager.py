class TimeframeManager:
    def __init__(self):
        self.supported_timeframes = ['1m', '5m', '15m']
        
    def validate_timeframes(self, data_dict):
        """
        Ensures the incoming data dictionary contains the required timeframes.
        """
        return all(tf in data_dict for tf in self.supported_timeframes)
