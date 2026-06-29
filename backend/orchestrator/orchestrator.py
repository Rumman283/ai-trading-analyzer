import sys
import json
import threading
from event_bus import EventBus
from engine_manager import EngineManager
from pipeline import Pipeline

class Orchestrator:
    def __init__(self):
        self.bus = EventBus()
        self.em = EngineManager(self.bus)
        self.pipeline = Pipeline(self.em, self.bus)
        
        # Subscribe to status updates to relay them to Electron
        self.bus.subscribe("status_update", self._on_status_update)
        self.bus.subscribe("error", self._on_error)
        
    def _on_status_update(self, data):
        # Relay status changes to stdout for Electron IPC mapping
        msg = {"type": "STATUS_UPDATE", "data": data}
        print(json.dumps(msg), flush=True)
        
    def _on_error(self, err_msg):
        msg = {"type": "ERROR", "data": err_msg}
        print(json.dumps(msg), flush=True)
        
    def run(self):
        # The orchestrator listens on STDIN for commands or data payloads from Electron
        # For Phase 1 Dashboard demo, if we receive an empty line or "TICK", we can generate mock OHLC to feed the pipeline
        
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break
                    
                line = line.strip()
                if line == "PING":
                    print(json.dumps({"type": "PONG"}), flush=True)
                    continue
                    
                # We expect a JSON payload containing the OHLC vector (from vision/capture)
                try:
                    payload = json.loads(line)
                    if payload.get("cmd") == "ANALYZE":
                        ohlc = payload.get("ohlc", [])
                        results = self.pipeline.process_frame_data(ohlc)
                        if results:
                            print(json.dumps({"type": "PIPELINE_RESULT", "data": results}), flush=True)
                except json.JSONDecodeError:
                    pass
                    
            except KeyboardInterrupt:
                break

if __name__ == "__main__":
    orc = Orchestrator()
    orc.run()
