class EngineManager:
    def __init__(self, event_bus):
        self.event_bus = event_bus
        self.engines = {
            "Capture": "Stopped",
            "Window": "Stopped",
            "Chart": "Stopped",
            "OHLC": "Stopped",
            "MarketStructure": "Stopped",
            "SMC": "Stopped",
            "Indicators": "Stopped",
            "MTF": "Stopped",
            "Decision": "Stopped",
            "GPT": "Stopped"
        }
        
    def update_status(self, engine_name, status):
        valid_statuses = ["Initializing", "Running", "Waiting", "Recovering", "Restarting", "Stopped", "Error"]
        if status in valid_statuses and engine_name in self.engines:
            self.engines[engine_name] = status
            self.event_bus.publish("status_update", {"engine": engine_name, "status": status})
            
    def get_all_statuses(self):
        return self.engines
