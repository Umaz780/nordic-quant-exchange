"""Limit order book with price-time priority. Prices are integer ticks."""
from bisect import insort
from collections import OrderedDict
from dataclasses import dataclass

BUY, SELL = 1, -1


@dataclass
class Order:
    id: int
    side: int
    price: int
    qty: int


@dataclass(frozen=True)
class Trade:
    maker_id: int
    taker_id: int
    price: int
    qty: int


class OrderBook:
    def __init__(self):
        # For each side: price -> orders in arrival order, plus sorted keys.
        # The key is -side * price, so the best price is always first.
        self._levels = {BUY: {}, SELL: {}}
        self._keys = {BUY: [], SELL: []}
        self._orders = {}
        self._next_id = 1

    def submit(self, side, qty, price=None):
        """Limit order if price is given, else market order.

        Returns (order_id, trades). An unfilled market remainder is dropped.
        """
        if side not in (BUY, SELL):
            raise ValueError("side must be BUY or SELL")
        if not isinstance(qty, int) or qty <= 0:
            raise ValueError("qty must be a positive integer")
        if price is not None and (not isinstance(price, int) or price <= 0):
            raise ValueError("price must be a positive integer")

        order_id, self._next_id = self._next_id, self._next_id + 1
        other, trades = -side, []
        while qty and self._keys[other]:
            best = self.best(other)
            if price is not None and side * (price - best) < 0:
                break
            queue = self._levels[other][best]
            maker = next(iter(queue.values()))  # oldest order at this price
            fill = min(qty, maker.qty)
            trades.append(Trade(maker.id, order_id, best, fill))
            qty -= fill
            maker.qty -= fill
            if maker.qty == 0:
                self.cancel(maker.id)

        if qty and price is not None:
            order = Order(order_id, side, price, qty)
            if price not in self._levels[side]:
                self._levels[side][price] = OrderedDict()
                insort(self._keys[side], -side * price)
            self._levels[side][price][order_id] = order
            self._orders[order_id] = order
        return order_id, trades

    def cancel(self, order_id):
        """Remove a resting order. Returns False if it is not in the book."""
        order = self._orders.pop(order_id, None)
        if order is None:
            return False
        queue = self._levels[order.side][order.price]
        del queue[order_id]
        if not queue:
            del self._levels[order.side][order.price]
            self._keys[order.side].remove(-order.side * order.price)
        return True

    def best(self, side):
        keys = self._keys[side]
        return -side * keys[0] if keys else None

    def depth(self, side, levels=5):
        result = []
        for key in self._keys[side][:levels]:
            price = -side * key
            result.append((price, sum(o.qty for o in self._levels[side][price].values())))
        return result
