"""European option pricing: Black-Scholes formula and Monte Carlo simulation."""
import random
from math import erf, exp, log, sqrt
from statistics import fmean, stdev


def norm_cdf(x):
    return 0.5 * (1 + erf(x / sqrt(2)))


def black_scholes(spot, strike, rate, vol, years, call=True):
    """Returns (price, delta)."""
    d1 = (log(spot / strike) + (rate + vol**2 / 2) * years) / (vol * sqrt(years))
    d2 = d1 - vol * sqrt(years)
    discounted = strike * exp(-rate * years)
    if call:
        return spot * norm_cdf(d1) - discounted * norm_cdf(d2), norm_cdf(d1)
    return discounted * norm_cdf(-d2) - spot * norm_cdf(-d1), norm_cdf(d1) - 1


def monte_carlo(spot, strike, rate, vol, years, call=True, paths=200_000, seed=1):
    """Returns (price, standard error). Uses antithetic variates."""
    rng = random.Random(seed)
    drift, spread = (rate - vol**2 / 2) * years, vol * sqrt(years)
    sign, discount = 1 if call else -1, exp(-rate * years)
    samples = []
    for _ in range(paths // 2):
        z = rng.gauss(0, 1)
        pair = [max(sign * (spot * exp(drift + spread * s) - strike), 0) for s in (z, -z)]
        samples.append(discount * sum(pair) / 2)
    return fmean(samples), stdev(samples) / sqrt(len(samples))


if __name__ == "__main__":
    args = (100, 105, 0.03, 0.2, 1.0)
    for call in (True, False):
        price, delta = black_scholes(*args, call=call)
        estimate, error = monte_carlo(*args, call=call)
        print(f"{'call' if call else 'put ':5} Black-Scholes {price:.4f} (delta {delta:.3f})"
              f"   Monte Carlo {estimate:.4f} +/- {1.96 * error:.4f}")
