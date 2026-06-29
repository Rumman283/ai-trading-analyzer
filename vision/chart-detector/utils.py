import cv2
import numpy as np
import time

def load_image(buffer_or_path):
    if isinstance(buffer_or_path, str):
        return cv2.imread(buffer_or_path)
    # Assume byte buffer
    nparr = np.frombuffer(buffer_or_path, np.uint8)
    return cv2.imdecode(nparr, cv2.IMREAD_COLOR)

def resize_image(image, scale_percent):
    width = int(image.shape[1] * scale_percent / 100)
    height = int(image.shape[0] * scale_percent / 100)
    return cv2.resize(image, (width, height), interpolation=cv2.INTER_AREA)

class Benchmark:
    def __init__(self):
        self.start_time = time.time()
        
    def end(self):
        return (time.time() - self.start_time) * 1000  # ms
