class EventBus:
    def __init__(self):
        self.subscribers = {}
        
    def subscribe(self, topic, callback):
        if topic not in self.subscribers:
            self.subscribers[topic] = []
        self.subscribers[topic].append(callback)
        
    def publish(self, topic, data):
        if topic in self.subscribers:
            for callback in self.subscribers[topic]:
                try:
                    callback(data)
                except Exception as e:
                    print(f"Error in subscriber for {topic}: {e}")
