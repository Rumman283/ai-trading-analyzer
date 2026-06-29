import time
import sys
import os
import psutil

sys.path.append(os.path.join(os.path.dirname(__file__), '../core/candle-engine'))

from ohlc_builder import OHLCBuilder
from serializer import Serializer

def run_validation():
    process = psutil.Process(os.getpid())
    builder = OHLCBuilder()
    
    raw_candles = []
    # Simulate 500 vision detected candles
    for i in range(500):
        raw_candles.append({
            "id": i,
            "x": i * 10,
            "bodyTop": 200 + (i % 10),
            "bodyBottom": 220 + (i % 10),
            "wickTop": 180,
            "wickBottom": 250,
            "color": "bullish" if i % 2 == 0 else "bearish"
        })
        
    start = time.time()
    history = builder.process_vision_candles(raw_candles)
    gen_latency = (time.time() - start) * 1000

    # Simulate real-time update of the last candle (same x)
    update_candle = [{
        "id": 499,
        "x": 4990, 
        "bodyTop": 190,
        "bodyBottom": 230,
        "wickTop": 170,
        "wickBottom": 260,
        "color": "bullish"
    }]
    
    start = time.time()
    updated_history = builder.process_vision_candles(update_candle)
    update_latency = (time.time() - start) * 1000
    
    # Data consistency check
    assert updated_history[-1]["high"] == -170
    assert len(updated_history) == 500
    
    # JSON Serialization
    json_data = Serializer.to_json(updated_history)
    
    ram_usage = process.memory_info().rss / (1024 * 1024)

    print(f"OHLC Generation Latency (500 candles): {gen_latency:.2f} ms")
    print(f"History Update Latency (1 candle): {update_latency:.2f} ms")
    print(f"Memory Usage: {ram_usage:.2f} MB")
    print(f"Data Consistency: PASS")

if __name__ == "__main__":
    run_validation()
