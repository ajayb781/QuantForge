from queue import Queue


class EventQueue:

    def __init__(self):
        self.queue = Queue()

    def push(self, event):
        self.queue.put(event)

    def pop(self):
        return self.queue.get_nowait()

    def is_empty(self):
        return self.queue.empty()

    def size(self):
        return self.queue.qsize()