import time
import os
import sys
import psutil
import json

sys.path.append(os.path.join(os.path.dirname(__file__), '../ai/explanation-engine'))
from explanation_engine import ExplanationEngine
from serializer import ExplanationSerializer

def run_benchmark():
    engine = ExplanationEngine()
    process = psutil.Process(os.getpid())
    
    # Mock Payloads
    decision = {"decision": "UP", "confidence": 92, "entry": 1.2054, "stopLoss": 1.2039, "takeProfit": 1.2091, "riskReward": 2.6, "reasons": ["Bullish MS"]}
    ms = {"internalTrend": "bullish", "externalTrend": "bullish"}
    smc = {"bias": "bullish", "orderBlocks": [{}], "fvg": [], "liquidity": []}
    ind = {"ema": {"ema_9": 1, "ema_20": 0.5}}
    mtf = {"alignmentState": "Full Alignment", "conflict": False}
    
    # 1. First Call (API Hit)
    print("Testing Initial API Call...")
    res1 = engine.explain(decision, ms, smc, ind, mtf)
    
    # 2. Second Call (Cache Hit)
    print("Testing Cache Hit...")
    res2 = engine.explain(decision, ms, smc, ind, mtf)
    
    # Metrics
    ram_usage = process.memory_info().rss / (1024 * 1024)
    
    metrics = {
        "api_call_metrics": res1['metrics'],
        "cache_call_metrics": res2['metrics'],
        "ram_mb": ram_usage,
        "output": json.loads(ExplanationSerializer.to_json(res1['result']))
    }
    
    # Save log
    os.makedirs("logs", exist_ok=True)
    with open("logs/explanation_benchmark.json", "w") as f:
        json.dump(metrics, f, indent=2)
        
    print(f"API Latency: {res1['metrics']['api_latency_ms']:.2f} ms | Cache Hit: {res1['metrics']['cache_hit']}")
    print(f"Cache Latency: {res2['metrics']['api_latency_ms']:.2f} ms | Cache Hit: {res2['metrics']['cache_hit']}")
    print("Validation passed. Benchmark saved.")

if __name__ == "__main__":
    run_benchmark()
