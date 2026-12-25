import unittest

from backtest import backtest, buy_and_hold, metrics, momentum


class BacktestTest(unittest.TestCase):
    def test_cost_is_paid_once_for_buy_and_hold(self):
        returns = backtest([100, 100, 100, 100], buy_and_hold, 1, 1, 4, cost=0.01)
        self.assertEqual(returns, [-0.01, 0.0, 0.0])

    def test_no_look_ahead(self):
        prices = [100, 101, 102, 103, 104, 105]
        changed = prices[:-1] + [50]
        first = backtest(prices, momentum, 2, 2, 6)
        second = backtest(changed, momentum, 2, 2, 6)
        self.assertEqual(first[:-1], second[:-1])
        self.assertLess(second[-1], 0)  # it was still invested when price fell

    def test_drawdown(self):
        self.assertAlmostEqual(metrics([0.1, -0.5, 0.1])["drawdown"], 0.5)


if __name__ == "__main__":
    unittest.main()
