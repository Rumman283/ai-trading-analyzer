class HistoryBuffer:
    def __init__(self, max_size=500):
        self.max_size = max_size
        self.history = []
        
    def add_or_update(self, candle):
        if not self.history:
            self._append(candle)
            return

        last_candle = self.history[-1]
        
        # Real-time update logic:
        # If the new candle is extremely close horizontally to the last one, it's an update to the current forming candle.
        # Otherwise, it's a new candle.
        if abs(candle["x"] - last_candle["x"]) < 5: 
            # Update latest
            candle["index"] = last_candle["index"]
            self.history[-1] = candle
        else:
            # New candle
            self._append(candle)
            
    def _append(self, candle):
        candle["index"] = len(self.history) if not self.history else self.history[-1]["index"] + 1
        self.history.append(candle)
        
        if len(self.history) > self.max_size:
            self.history.pop(0)
            
    def get_all(self):
        return self.history
