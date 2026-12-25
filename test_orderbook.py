import random
import unittest

from orderbook import BUY, SELL, OrderBook, Trade


class OrderBookTest(unittest.TestCase):
    def setUp(self):
        self.book = OrderBook()

    def test_time_priority(self):
        first, _ = self.book.submit(SELL, 5, 100)
        self.book.submit(SELL, 5, 100)
        taker, trades = self.book.submit(BUY, 5, 100)
        self.assertEqual(trades, [Trade(first, taker, 100, 5)])

    def test_price_priority_and_maker_price(self):
        self.book.submit(SELL, 5, 102)
        self.book.submit(SELL, 5, 101)
        _, trades = self.book.submit(BUY, 8, 105)
        self.assertEqual([(t.price, t.qty) for t in trades], [(101, 5), (102, 3)])

    def test_partial_fill_rests(self):
        self.book.submit(SELL, 3, 100)
        self.book.submit(BUY, 10, 100)
        self.assertEqual(self.book.depth(BUY), [(100, 7)])
        self.assertIsNone(self.book.best(SELL))

    def test_market_order_never_rests(self):
        _, trades = self.book.submit(BUY, 10)
        self.assertEqual(trades, [])
        self.assertIsNone(self.book.best(BUY))

    def test_cancel(self):
        order_id, _ = self.book.submit(BUY, 1, 99)
        self.assertTrue(self.book.cancel(order_id))
        self.assertFalse(self.book.cancel(order_id))
        self.assertEqual(self.book.depth(BUY), [])

    def test_invalid_input(self):
        for args in [(0, 1, 1), (BUY, 0, 1), (BUY, 1, -5), (BUY, 1.5, 1)]:
            with self.assertRaises(ValueError):
                self.book.submit(*args)

    def test_matches_simple_reference_model(self):
        """Compare with a slow, obviously correct version on random orders."""
        for seed in range(50):
            rng, book, resting = random.Random(seed), OrderBook(), []
            for _ in range(300):
                if resting and rng.random() < 0.2:
                    victim = rng.choice(resting)
                    resting.remove(victim)
                    self.assertTrue(book.cancel(victim[0]))
                    continue
                side, qty = rng.choice([BUY, SELL]), rng.randint(1, 20)
                price = None if rng.random() < 0.1 else rng.randint(95, 105)
                order_id, trades = book.submit(side, qty, price)
                expected = []
                matches = sorted(
                    (o for o in resting if o[1] == -side
                     and (price is None or side * (price - o[2]) >= 0)),
                    key=lambda o: (side * o[2], o[0]))
                for maker in matches:
                    if not qty:
                        break
                    fill = min(qty, maker[3])
                    expected.append(Trade(maker[0], order_id, maker[2], fill))
                    qty -= fill
                    maker[3] -= fill
                resting = [o for o in resting if o[3]]
                if qty and price is not None:
                    resting.append([order_id, side, price, qty])
                self.assertEqual(trades, expected, f"seed {seed}")


if __name__ == "__main__":
    unittest.main()
