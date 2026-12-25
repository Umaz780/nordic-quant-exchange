# Nordic Quant Exchange

A small research project in Python: a limit order book, trading strategies with risk limits, a backtester and option pricing. No dependencies outside the standard library.

[Live browser demo](https://umaz780.github.io/nordic-quant-exchange/) (a separate JavaScript version, not running the Python code).

## Run it

```
python3 -m unittest          # 19 tests
python3 benchmark.py         # order throughput
python3 simulation.py        # strategies in a simulated market
python3 backtest.py          # downloads S&P 500 data on first run
python3 stat_arb.py          # pairs trading study
python3 options.py           # option pricing
```

## Matching engine

Orders are matched by price, then by arrival time. Trades happen at the resting order's price. Prices are integer ticks to avoid rounding errors. The engine is checked against a slower reference model on 15,000 random actions. It processed about 660,000 limit orders per second on the development machine.

## Results

### Simulated market (100 runs, profit after fees, start capital 100,000)

| Strategy | Mean | Runs with profit |
|---|---|---|
| Market making | +108 | 100% |
| Momentum | +119 (large spread) | 61% |
| Mean reversion | -140 | 0% |

The background traders are random and uninformed, which strongly favours the market maker.

### S&P 500 backtest (parameters chosen 2000-2010, tested 2010-2020, 0.1% trading cost)

| Strategy | Return per year | Sharpe | Max drawdown |
|---|---|---|---|
| Buy and hold | 9.9% | 0.63 | 33.9% |
| Momentum | 3.6% | 0.37 | 17.8% |
| Mean reversion | 0.8% | 0.13 | 42.7% |

**Neither strategy beat buy and hold.** Momentum had a smaller drawdown but a much lower return.

### Pairs trading (200 simulated pairs)

Linked series were profitable in every run. Unrelated series (the control) averaged close to zero, with 56% of runs profitable. This validates the method on data built to contain the effect; it says nothing about real markets.

### Option pricing

For a one-year call (spot 100, strike 105, rate 3%, volatility 20%), Black-Scholes gives 7.128 and Monte Carlo 7.136 ± 0.045 (95% interval).

## Limitations

- Index data excludes dividends, and cash earns no interest.
- One market and one train/test split, so the results are not general conclusions.
- No latency, queue position modelling or market impact beyond the order book itself.
- Self-trade prevention is not implemented in the Python order book.

## How this was made

Built with help from an AI assistant (Claude).
