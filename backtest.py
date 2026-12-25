"""Backtest daily strategies on historical S&P 500 closing prices.

Parameters are chosen on the first half of the data and judged on the second.
A signal computed on day t is only traded from day t to day t+1.
"""
import csv
import os
import urllib.request
from math import sqrt
from statistics import fmean, stdev

URL = "https://raw.githubusercontent.com/vega/vega-datasets/main/data/sp500-2000.csv"
FILE = "sp500.csv"
COST = 0.001  # 0.1 % of the amount traded


def load():
    if not os.path.exists(FILE):
        urllib.request.urlretrieve(URL, FILE)
    with open(FILE) as f:
        rows = list(csv.DictReader(f))
    return [r["date"] for r in rows], [float(r["close"]) for r in rows]


def buy_and_hold(prices, window):
    return 1


def momentum(prices, window):  # invested when price is above its moving average
    return 1 if prices[-1] > fmean(prices[-window:]) else 0


def mean_reversion(prices, window):  # invested when price is below it
    return 1 if prices[-1] < fmean(prices[-window:]) else 0


def backtest(prices, strategy, window, start, end, cost=COST):
    """Daily net returns for days start..end-1. Position is 0 (cash) or 1."""
    returns, held = [], 0
    for t in range(start, end):
        target = strategy(prices[max(0, t - window):t], window)  # up to day t-1
        change = prices[t] / prices[t - 1] - 1
        returns.append(target * change - cost * abs(target - held))
        held = target
    return returns


def metrics(returns):
    value, peak, drawdown = 1.0, 1.0, 0.0
    for r in returns:
        value *= 1 + r
        peak = max(peak, value)
        drawdown = max(drawdown, 1 - value / peak)
    spread = stdev(returns)
    return {
        "annual": value ** (252 / len(returns)) - 1,
        "sharpe": fmean(returns) / spread * sqrt(252) if spread else 0.0,
        "drawdown": drawdown,
    }


def main():
    dates, prices = load()
    split, warmup = len(prices) // 2, 201
    print(f"Choose window on {dates[warmup]} to {dates[split - 1]}")
    print(f"Test on          {dates[split]} to {dates[-1]}\n")
    print(f"{'strategy':16}{'window':>7}{'per year':>10}{'Sharpe':>8}{'max fall':>10}")
    for strategy in (buy_and_hold, momentum, mean_reversion):
        windows = [1] if strategy is buy_and_hold else [10, 20, 50, 100, 200]
        best = max(windows, key=lambda w: metrics(
            backtest(prices, strategy, w, warmup, split))["sharpe"])
        m = metrics(backtest(prices, strategy, best, split, len(prices)))
        print(f"{strategy.__name__:16}{best:>7}{m['annual']:>10.1%}"
              f"{m['sharpe']:>8.2f}{m['drawdown']:>10.1%}")


if __name__ == "__main__":
    main()
