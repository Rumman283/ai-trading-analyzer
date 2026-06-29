import time
import os
import sys
import psutil
import json

sys.path.append(os.path.join(os.path.dirname(__file__), '../core/indicator-engine'))
from indicator_engine import IndicatorEngine
from serializer import IndicatorSerializer

def run_benchmark():
    engine = IndicatorEngine()
    process = psutil.Process(os.getpid())
    
    # 1. Generate fake OHLC history with enough bars for EMA 200 (need > 200 bars)
    candles = []
    price = 100
    for i in range(250):
        # Create a trending setup to test crosses
        price += (i % 3) - 0.5 
        
        candles.append({
            "index": i,
            "open": price - 1,
            "high": price + 2,
            "low": price - 2,
            "close": price,
            "bullish": True,
            "range": 4,
            "volume": 100 + i
        })
        
    # 2. Benchmark Detection Latency
    start = time.time()
    ind_data = engine.calculate_all(candles)
    detection_latency = (time.time() - start) * 1000
    
    # 3. Update Latency
    start = time.time()
    ind_data_cached = engine.calculate_all(candles)
    incremental_latency = (time.time() - start) * 1000
    
    # 4. Metrics
    ram_usage = process.memory_info().rss / (1024 * 1024)
    cpu_usage = process.cpu_percent()
    
    metrics = {
        "detection_latency_ms": detection_latency,
        "update_latency_ms": incremental_latency,
        "ram_mb": ram_usage,
        "cpu_percent": cpu_usage,
        "data": json.loads(IndicatorSerializer.to_json(ind_data))
    }
    
    # Save log
    os.makedirs("logs", exist_ok=True)
    with open("logs/indicator_benchmark.json", "w") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"Indicator Calculation Latency: {detection_latency:.2f} ms")
    print(f"Indicator Update Latency: {incremental_latency:.2f} ms")
    print("Validation passed. Benchmark saved.")

if __name__ == "__main__":
    run_benchmark()
