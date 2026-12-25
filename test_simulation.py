import unittest

from orderbook import BUY, SELL
from risk import CAPITAL, Account
from simulation import run


class RiskTest(unittest.TestCase):
    def test_position_limit(self):
        account = Account(max_position=100)
        account.fill(BUY, 80, 7500)
        self.assertEqual(account.allowed(BUY, 50), 20)
        self.assertEqual(account.allowed(SELL, 500), 180)

    def test_loss_limit_halts(self):
        account = Account(max_drawdown=0.01)
        account.fill(BUY, 500, 7500)
        account.check(7500)
        self.assertFalse(account.halted)
        account.check(7300)
        self.assertTrue(account.halted)


class SimulationTest(unittest.TestCase):
    def test_nothing_is_created_or_lost(self):
        accounts, _ = run(seed=1, steps=500)
        self.assertEqual(sum(a.position for a in accounts.values()), 0)
        total = sum(a.cash + a.fees for a in accounts.values())
        self.assertAlmostEqual(total, CAPITAL * len(accounts), places=4)

    def test_same_seed_gives_same_result(self):
        first, second = run(seed=7, steps=300), run(seed=7, steps=300)
        self.assertEqual(first[1], second[1])
        for name in first[0]:
            self.assertEqual(first[0][name].cash, second[0][name].cash)


if __name__ == "__main__":
    unittest.main()
