import time
import os
import json
import psutil
import cv2
import threading

class BenchmarkModule:
    def __init__(self):
        self.process = psutil.Process(os.getpid())
        self.total_frames = 0
        self.dropped_frames = 0
        self.total_latency = 0.0
        self.start_time = time.time()
        self.last_print_time = self.start_time
        
        self.logs_dir = "logs"
        self.debug_dir = os.path.join(self.logs_dir, "debug")
        os.makedirs(self.debug_dir, exist_ok=True)
        
        self.metrics_file = os.path.join(self.logs_dir, "benchmark.json")

    def record_frame(self, latency_ms, queue_size=0, dropped=False):
        self.total_frames += 1
        self.total_latency += latency_ms
        if dropped:
            self.dropped_frames += 1
            
        current_time = time.time()
        if current_time - self.last_print_time >= 5.0:
            self._print_metrics(current_time, queue_size)
            self.last_print_time = current_time

    def _print_metrics(self, current_time, queue_size):
        elapsed = current_time - self.start_time
        fps = self.total_frames / elapsed if elapsed > 0 else 0
        avg_latency = self.total_latency / self.total_frames if self.total_frames > 0 else 0
        
        cpu_usage = self.process.cpu_percent()
        ram_usage = self.process.memory_info().rss / (1024 * 1024) # MB
        
        metrics = {
            "fps": round(fps, 2),
            "avg_latency_ms": round(avg_latency, 2),
            "cpu_percent": round(cpu_usage, 2),
            "ram_mb": round(ram_usage, 2),
            "queue_size": queue_size,
            "dropped_frames": self.dropped_frames,
            "total_frames": self.total_frames,
            "timestamp": current_time
        }
        
        print(f"FPS: {metrics['fps']} | Latency: {metrics['avg_latency_ms']} ms | "
              f"CPU: {metrics['cpu_percent']}% | RAM: {metrics['ram_mb']} MB | "
              f"Dropped Frames: {metrics['dropped_frames']}")
              
        with open(self.metrics_file, "w") as f:
            json.dump(metrics, f, indent=2)

    def save_debug_frame(self, image, frame_id):
        if frame_id % 100 == 0:
            path = os.path.join(self.debug_dir, f"frame_{frame_id}.jpg")
            cv2.imwrite(path, image)

class ReplayMode:
    def __init__(self, service_callback):
        self.dataset_dir = os.path.join("dataset", "screenshots")
        os.makedirs(self.dataset_dir, exist_ok=True)
        self.service_callback = service_callback
        
    def run(self):
        images = [f for f in os.listdir(self.dataset_dir) if f.endswith('.jpg') or f.endswith('.png')]
        if not images:
            print("No images found in dataset/screenshots/")
            return
            
        print(f"Starting replay of {len(images)} images...")
        for img_name in sorted(images):
            path = os.path.join(self.dataset_dir, img_name)
            self.service_callback(path)
            time.sleep(0.25) # Simulate 4 FPS
