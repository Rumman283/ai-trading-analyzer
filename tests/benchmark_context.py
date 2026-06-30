import time
import os
import sys
import psutil
import json

sys.path.append(os.path.join(os.path.dirname(__file__), '../backend/ai'))
from context_builder import ContextBuilder
from serializer import ContextSerializer

def estimate_tokens(text: str) -> int:
    # A rough estimate: 1 token ~= 4 chars in English text
    return len(text) // 4

def run_benchmark():
    print("--- Starting AI Context Engine Benchmark ---")
    
    builder = ContextBuilder()
    serializer = ContextSerializer()
    
    # Mock engine outputs
    mock_engine_outputs = {
        "metadata": {"symbol": "EURUSD", "timeframe": "5m", "broker": "Quotex", "platform": "Web"},
        "vision": {"chart_hash": "a1b2c3d4e5", "frame_id": "f_1234"},
        "market_structure": {
            "trend": "bullish",
            "bos": [{"level": 1.1000}],
            "choch": [],
            "_health": {"status": "ok", "latency": 1.2, "confidence": 95.0}
        },
        "smc": {
            "order_blocks": [{"type": "bullish", "top": 1.0950, "bottom": 1.0940}],
            "_health": {"status": "ok", "latency": 3.1, "confidence": 90.0}
        },
        "indicator": {
            "_health": {"status": "ok", "latency": 0.5, "confidence": 88.0}
        },
        "decision": {
            "signal": "BUY",
            "_health": {"status": "ok", "latency": 0.2, "confidence": 92.0}
        },
        "performance": {
            "latencies": {"vision": 15.0, "smc": 3.1},
            "fps": 60.0
        }
    }
    
    # Warmup
    _ = builder.build_context(mock_engine_outputs)
    
    total_time = 0.0
    iterations = 1000
    last_context = None
    
    for _ in range(iterations):
        t0 = time.perf_counter()
        last_context = builder.build_context(mock_engine_outputs)
        t1 = time.perf_counter()
        total_time += (t1 - t0)
        
    avg_latency = (total_time / iterations) * 1000
    
    print(f"\\n[Performance]")
    print(f"Iterations: {iterations}")
    print(f"Average Latency: {avg_latency:.3f} ms (Target < 2.0 ms)")
    
    if last_context:
        compact_json = serializer.to_compact_json(last_context)
        pretty_json = serializer.to_pretty_json(last_context)
        prompt_json = serializer.to_prompt_json(last_context)
        
        compact_bytes = len(compact_json.encode('utf-8'))
        
        print(f"\\n[Payload Size]")
        print(f"Compact JSON: {compact_bytes} bytes ({compact_bytes / 1024:.2f} KB)")
        print(f"Pretty JSON: {len(pretty_json.encode('utf-8'))} bytes")
        
        print(f"\\n[Token Estimation]")
        print(f"Compact JSON Tokens: ~{estimate_tokens(compact_json)}")
        print(f"Prompt JSON Tokens: ~{estimate_tokens(prompt_json)}")
        
        print(f"\\n[Validation]")
        print(f"Validation Errors: {len(last_context.ai_flags.errors)}")
        print(f"Context ID: {last_context.metadata.context_id}")
        
    print("\\n--- Benchmark Complete ---")

if __name__ == "__main__":
    run_benchmark()
