import unittest
from math import exp

from options import black_scholes, monte_carlo
from stat_arb import fit, simulate_pair

ARGS = (100, 105, 0.03, 0.2, 1.0)


class OptionsTest(unittest.TestCase):
    def test_known_value(self):
        price, _ = black_scholes(100, 100, 0.05, 0.2, 1.0)
        self.assertAlmostEqual(price, 10.4506, places=4)

    def test_put_call_parity(self):
        call, _ = black_scholes(*ARGS)
        put, _ = black_scholes(*ARGS, call=False)
        self.assertAlmostEqual(call - put, 100 - 105 * exp(-0.03), places=10)

    def test_monte_carlo_agrees(self):
        exact, _ = black_scholes(*ARGS)
        estimate, error = monte_carlo(*ARGS)
        self.assertLess(abs(estimate - exact), 4 * error)


class StatArbTest(unittest.TestCase):
    def test_fit_recovers_line(self):
        a, b, sd = fit([1, 2, 3, 4], [5, 7, 9, 11])
        self.assertEqual((round(a, 9), round(b, 9), round(sd, 9)), (3, 2, 0))

    def test_linked_pair_has_hedge_ratio_near_one(self):
        _, b, _ = fit(*simulate_pair(1))
        self.assertAlmostEqual(b, 1, delta=0.2)


if __name__ == "__main__":
    unittest.main()
