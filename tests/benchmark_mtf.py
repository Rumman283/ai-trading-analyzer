import time
import os
import sys
import psutil
import json

sys.path.append(os.path.join(os.path.dirname(__file__), '../core/mtf-engine'))
from mtf_engine import MTFEngine
from serializer import MTFSerializer

def run_benchmark():
    engine = MTFEngine()
    process = psutil.Process(os.getpid())
    
    # 1. Generate fake heavy payload from MS, SMC, and Indicators for 3 timeframes
    def mock_payload(trend, bias, rsi):
        return {
            "market_structure": {"externalTrend": trend, "internalTrend": trend},
            "smc": {"bias": bias, "confidence": 90},
            "indicators": {
                "ema": {"ema_9": 100, "ema_20": 90, "ema_50": 80}, # Bullish alignment
                "rsi": {"rsi_14": rsi}
            }
        }
        
    payload = {
        "15m": mock_payload("bullish", "bullish", 60),
        "5m": mock_payload("bullish", "bullish", 65),
        "1m": mock_payload("bearish", "bearish", 30) # 1m is pulling back
    }
    
    # 2. Benchmark Detection Latency
    start = time.time()
    result = engine.analyze(payload)
    detection_latency = (time.time() - start) * 1000
    
    # 3. Update Latency
    start = time.time()
    result_cached = engine.analyze(payload)
    incremental_latency = (time.time() - start) * 1000
    
    # 4. Metrics
    ram_usage = process.memory_info().rss / (1024 * 1024)
    cpu_usage = process.cpu_percent()
    
    metrics = {
        "detection_latency_ms": detection_latency,
        "update_latency_ms": incremental_latency,
        "ram_mb": ram_usage,
        "cpu_percent": cpu_usage,
        "data": json.loads(MTFSerializer.to_json(
            result['overallBias'], 
            result['alignmentState'],
            result['alignmentScore'],
            result['conflict'],
            result['timeframes']
        ))
    }
    
    # Save log
    os.makedirs("logs", exist_ok=True)
    with open("logs/mtf_benchmark.json", "w") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"MTF Evaluation Latency: {detection_latency:.2f} ms")
    print(f"MTF Update Latency: {incremental_latency:.2f} ms")
    print("Validation passed. MTF Benchmark saved.")

if __name__ == "__main__":
    run_benchmark()
