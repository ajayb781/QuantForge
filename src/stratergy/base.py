from abc import ABC, abstractmethod


class BaseStrategy(ABC):

    def __init__(self, event_queue):
        self.event_queue = event_queue

    @abstractmethod
    def on_market_event(self, event):
        pass