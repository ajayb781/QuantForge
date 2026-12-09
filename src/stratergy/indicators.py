from collections import deque

class EMA:

    def __init__(self, period: int):

        if period <= 0:
            raise ValueError("Period must be positive")

        self.period = period
        self.alpha = 2 / (period + 1)
        self.value = None

    def update(self, price: float):

        if self.value is None:
            self.value = price

        else:
            self.value = (
                self.alpha * price
                + (1 - self.alpha) * self.value
            )

        return self.value



class SMA:

    def __init__(self, period: int):

        if period <= 0:
            raise ValueError("Period must be positive")

        self.period = period
        self.prices = deque()
        self.total = 0.0

    def update(self, price: float):

        self.prices.append(price)
        self.total += price

        if len(self.prices) > self.period:
            self.total -= self.prices.popleft()

        if len(self.prices) < self.period:
            return None

        return self.total / self.period



class RSI:

    def __init__(self, period: int = 14):

        if period <= 0:
            raise ValueError("Period must be positive")

        self.period = period
        self.previous_price = None

        self.avg_gain = 0.0
        self.avg_loss = 0.0

        self.count = 0

    def update(self, price: float):

        if self.previous_price is None:
            self.previous_price = price
            return None

        change = price - self.previous_price
        self.previous_price = price

        gain = max(change, 0)
        loss = max(-change, 0)

        if self.count < self.period:

            self.avg_gain += gain
            self.avg_loss += loss
            self.count += 1

            if self.count < self.period:
                return None

            self.avg_gain /= self.period
            self.avg_loss /= self.period

        else:

            self.avg_gain = (
                self.avg_gain * (self.period - 1) + gain
            ) / self.period

            self.avg_loss = (
                self.avg_loss * (self.period - 1) + loss
            ) / self.period

        if self.avg_loss == 0:
            return 50.0 if self.avg_gain == 0 else 100.0

        rs = self.avg_gain / self.avg_loss

        return 100 - (100 / (1 + rs))