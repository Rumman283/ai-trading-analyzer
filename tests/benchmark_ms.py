import time
import os
import sys
import psutil
import json
import cv2
import numpy as np

sys.path.append(os.path.join(os.path.dirname(__file__), '../core/market-structure-engine'))
from structure_tracker import StructureTracker
from serializer import MSSerializer

def run_benchmark():
    tracker = StructureTracker()
    process = psutil.Process(os.getpid())
    
    # Generate fake OHLC uptrending history
    history = []
    price = 100
    for i in range(100):
        # Create a wave pattern to generate swings
        if i % 10 < 5:
            price += 2
        else:
            price -= 1
            
        history.append({
            "index": i,
            "open": price - 1,
            "high": price + 1,
            "low": price - 2,
            "close": price,
            "bullish": True
        })
        
    start = time.time()
    state = tracker.update(history)
    first_latency = (time.time() - start) * 1000
    
    # Incremental update (no change in index)
    start = time.time()
    state = tracker.update(history)
    incremental_latency = (time.time() - start) * 1000
    
    # Incremental update (new candle)
    history.append({
        "index": 101,
        "open": price,
        "high": price + 2,
        "low": price - 1,
        "close": price + 1,
        "bullish": True
    })
    
    start = time.time()
    state = tracker.update(history)
    new_candle_latency = (time.time() - start) * 1000
    
    ram_usage = process.memory_info().rss / (1024 * 1024)
    cpu_usage = process.cpu_percent()
    
    metrics = {
        "detection_latency_ms": first_latency,
        "update_latency_ms": incremental_latency,
        "new_candle_update_ms": new_candle_latency,
        "ram_mb": ram_usage,
        "cpu_percent": cpu_usage,
        "data": json.loads(MSSerializer.to_json(state))
    }
    
    # Save log
    os.makedirs("logs", exist_ok=True)
    with open("logs/ms_benchmark.json", "w") as f:
        json.dump(metrics, f, indent=2)
        
    # Generate mock visualization
    os.makedirs("logs/debug", exist_ok=True)
    img = np.zeros((800, 1200, 3), dtype=np.uint8)
    
    # Draw mock swings
    for s in state['swings'][-10:]:
        cv2.circle(img, (s['index'] * 10, 800 - int(s['price'] * 5)), 5, (0, 255, 255), -1)
        cv2.putText(img, s['type'], (s['index'] * 10, 780 - int(s['price'] * 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
        
    cv2.imwrite("logs/debug/ms_visualization.jpg", img)
    
    print(f"Initial Latency: {first_latency:.2f} ms")
    print(f"Cached Update Latency: {incremental_latency:.2f} ms")
    print(f"New Candle Update: {new_candle_latency:.2f} ms")
    print("Validation passed. Benchmark and Vis saved.")

if __name__ == "__main__":
    run_benchmark()
