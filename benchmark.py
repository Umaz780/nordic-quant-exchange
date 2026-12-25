import random
import time

from orderbook import BUY, SELL, OrderBook

N = 200_000
rng = random.Random(1)
orders = [(rng.choice([BUY, SELL]), rng.randint(1, 100), rng.randint(9950, 10050))
          for _ in range(N)]
book = OrderBook()
start = time.perf_counter()
for order in orders:
    book.submit(*order)
seconds = time.perf_counter() - start
print(f"{N:,} orders in {seconds:.2f} s = {N / seconds:,.0f} orders/s")
