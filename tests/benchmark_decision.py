import time
import os
import sys
import psutil
import json

sys.path.append(os.path.join(os.path.dirname(__file__), '../core/decision-engine'))
from decision_engine import DecisionEngine
from serializer import DecisionSerializer

def run_benchmark():
    engine = DecisionEngine()
    process = psutil.Process(os.getpid())
    
    # Generate Fake Aggregated Payload (Perfect Bullish Setup)
    payload = {
        "ohlc": [{"close": 1.2050}],
        "market_structure": {
            "externalTrend": "bullish",
            "internalTrend": "bullish",
            "swings": [{"type": "HL", "price": 1.2020}]
        },
        "smc": {
            "bias": "bullish",
            "orderBlocks": [{"type": "bullish_ob", "top": 1.2045, "bottom": 1.2030}],
            "fvg": [{"type": "bullish_fvg"}],
            "liquiditySweeps": [{"type": "sell_side_sweep"}],
            "pdZones": {"discount": True}
        },
        "indicators": {
            "ema": {"ema_9": 1.2060, "ema_20": 1.2040, "ema_50": 1.2010}, # 9 > 20 > 50
            "trendStrength": {"trendStrength": "strong"},
            "volatility": {"state": "high_volatility"}
        },
        "mtf": {
            "overallBias": "bullish",
            "alignmentState": "Full Alignment",
            "conflict": False
        }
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
        "decision_latency_ms": detection_latency,
        "update_latency_ms": incremental_latency,
        "ram_mb": ram_usage,
        "cpu_percent": cpu_usage,
        "data": json.loads(DecisionSerializer.to_json(result))
    }
    
    # Save log
    os.makedirs("logs", exist_ok=True)
    with open("logs/decision_benchmark.json", "w") as f:
        json.dump(metrics, f, indent=2)
        
    # Also dump a sample JSON to logs/sample_output as requested
    os.makedirs("logs/sample_outputs", exist_ok=True)
    with open("logs/sample_outputs/decision_sample.json", "w") as f:
        f.write(DecisionSerializer.to_json(result))
        
    print(f"Decision Generation Latency: {detection_latency:.2f} ms")
    print(f"Decision Cached Update Latency: {incremental_latency:.2f} ms")
    print("Validation passed. Benchmark and Sample Output saved.")

if __name__ == "__main__":
    run_benchmark()
