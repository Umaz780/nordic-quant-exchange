"""Pairs trading on simulated prices.

The hedge ratio and spread statistics are estimated on the first half only.
A control with two unrelated series shows what happens without a real link.
"""
import random
from statistics import fmean, stdev


def simulate_pair(seed, n=2000, linked=True):
    rng = random.Random(seed)
    x, y, gap, own = [100.0], [], 0.0, 100.0
    for _ in range(n - 1):
        x.append(x[-1] + rng.gauss(0, 1))
    for price in x:
        gap = 0.9 * gap + rng.gauss(0, 1)  # temporary, mean-reverting deviation
        own += rng.gauss(0, 1)
        y.append(price + gap if linked else own)
    return x, y


def fit(x, y):
    """Least squares y = a + b * x. Returns a, b and the residual std."""
    mx, my = fmean(x), fmean(y)
    b = sum((i - mx) * (j - my) for i, j in zip(x, y)) / sum((i - mx) ** 2 for i in x)
    a = my - b * mx
    return a, b, stdev(j - a - b * i for i, j in zip(x, y))


def trade(x, y, entry=2.0, exit=0.5, cost=0.05):
    """Profit on the second half, per one unit of the spread."""
    split = len(x) // 2
    a, b, sd = fit(x[:split], y[:split])
    position, profit = 0, 0.0
    for t in range(split, len(x)):
        if position:
            profit += position * ((y[t] - y[t - 1]) - b * (x[t] - x[t - 1]))
        z = (y[t] - a - b * x[t]) / sd
        target = position
        if abs(z) > entry:
            target = -1 if z > 0 else 1
        elif abs(z) < exit:
            target = 0
        if t == len(x) - 1:
            target = 0
        profit -= cost * abs(target - position) * (1 + abs(b))
        position = target
    return profit


if __name__ == "__main__":
    for linked in (True, False):
        profits = [trade(*simulate_pair(seed, linked=linked)) for seed in range(200)]
        wins = sum(p > 0 for p in profits) / len(profits)
        name = "linked pair" if linked else "unrelated (control)"
        print(f"{name:22} mean {fmean(profits):8.1f}   std {stdev(profits):6.1f}"
              f"   profitable {wins:.0%}")
