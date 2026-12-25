"""Each strategy returns a list of (side, qty, price). price=None is a market order."""
from statistics import fmean

from orderbook import BUY, SELL


def market_making(prices, position, half_spread=2):
    skew = round(position / 100)  # lower quotes when long, raise them when short
    mid = prices[-1]
    return [(BUY, 60, mid - half_spread - skew), (SELL, 60, mid + half_spread - skew)]


def momentum(prices, position):
    if len(prices) < 50 or len(prices) % 5:
        return []
    signal = fmean(prices[-10:]) - fmean(prices[-50:])
    if abs(signal) <= 2:
        return []
    return [(BUY if signal > 0 else SELL, 40, None)]


def mean_reversion(prices, position):
    if len(prices) < 50 or len(prices) % 5:
        return []
    deviation = prices[-1] - fmean(prices[-50:])
    if abs(deviation) > 5:
        return [(BUY if deviation < 0 else SELL, 40, None)]
    if position:  # price is back to normal: close the position
        return [(SELL if position > 0 else BUY, min(40, abs(position)), None)]
    return []


STRATEGIES = {
    "market_making": market_making,
    "momentum": momentum,
    "mean_reversion": mean_reversion,
}
