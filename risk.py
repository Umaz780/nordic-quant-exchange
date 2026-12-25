"""Accounting and risk limits for one trader."""

TICK = 0.02
CAPITAL = 100_000.0


class Account:
    def __init__(self, max_position=500, max_drawdown=0.02):
        self.max_position, self.max_drawdown = max_position, max_drawdown
        self.cash, self.position, self.fees = CAPITAL, 0, 0.0
        self.peak, self.worst_drawdown, self.halted = CAPITAL, 0.0, False

    def allowed(self, side, qty):
        """Largest part of an order that keeps the position within the limit."""
        return max(0, min(qty, self.max_position - side * self.position))

    def fill(self, side, qty, price, fee_per_unit=0.0):
        fee = qty * fee_per_unit
        self.cash -= side * qty * price * TICK + fee
        self.position += side * qty
        self.fees += fee

    def equity(self, price):
        return self.cash + self.position * price * TICK

    def check(self, price):
        """Update drawdown and stop the trader if the loss limit is breached."""
        value = self.equity(price)
        self.peak = max(self.peak, value)
        drawdown = 1 - value / self.peak
        self.worst_drawdown = max(self.worst_drawdown, drawdown)
        if drawdown > self.max_drawdown:
            self.halted = True
