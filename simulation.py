"""Strategies trade against random background traders in one order book."""
import random
from statistics import fmean, stdev

from orderbook import BUY, SELL, OrderBook
from risk import CAPITAL, Account
from strategies import STRATEGIES

FEE = 0.005  # paid per unit by the side that takes liquidity


def run(seed, steps=3000, fee=FEE, max_drawdown=0.02):
    rng, book = random.Random(seed), OrderBook()
    accounts = {name: Account(max_drawdown=max_drawdown) for name in STRATEGIES}
    accounts["noise"] = Account(max_position=10**9, max_drawdown=1.0)
    owners, quotes, noise_orders = {}, [], []
    fair, last, prices = 7500.0, 7500, [7500]

    def send(name, side, qty, price):
        nonlocal last
        account = accounts[name]
        qty = account.allowed(side, qty)
        if not qty:
            return None
        order_id, trades = book.submit(side, qty, price)
        owners[order_id] = name
        for trade in trades:
            account.fill(side, trade.qty, trade.price, fee)
            accounts[owners[trade.maker_id]].fill(-side, trade.qty, trade.price)
            last = trade.price
        return order_id

    for step in range(steps):
        fair += rng.uniform(-1.5, 1.5)
        for order_id in quotes:  # market maker replaces its quotes every step
            book.cancel(order_id)
        quotes = []
        for order_id, born in noise_orders:
            if step - born >= 40:
                book.cancel(order_id)
        noise_orders = [(i, born) for i, born in noise_orders if step - born < 40]

        for name, strategy in STRATEGIES.items():
            account = accounts[name]
            if account.halted:  # loss limit hit: close the position and stop
                if account.position:
                    side = SELL if account.position > 0 else BUY
                    send(name, side, abs(account.position), None)
                continue
            for side, qty, price in strategy(prices, account.position):
                order_id = send(name, side, qty, price)
                if name == "market_making" and order_id:
                    quotes.append(order_id)

        for _ in range(5):
            side = rng.choice([BUY, SELL])
            if rng.random() < 0.2:
                send("noise", side, rng.randint(10, 59), None)
            else:
                price = round(fair) - side * rng.randint(-1, 7)
                order_id = send("noise", side, rng.randint(10, 99), price)
                noise_orders.append((order_id, step))

        prices.append(last)
        for account in accounts.values():
            account.check(last)
    return accounts, last


def report(runs=100):
    results = [run(seed) for seed in range(runs)]
    print(f"{runs} simulations, profit and loss after fees\n")
    print(f"{'strategy':16}{'mean':>10}{'std':>10}{'profitable':>12}{'stopped':>9}")
    for name in STRATEGIES:
        pnl = [acc[name].equity(last) - CAPITAL for acc, last in results]
        wins = sum(p > 0 for p in pnl) / runs
        stopped = sum(acc[name].halted for acc, _ in results)
        print(f"{name:16}{fmean(pnl):>10.0f}{stdev(pnl):>10.0f}{wins:>12.0%}{stopped:>9}")


if __name__ == "__main__":
    report()
