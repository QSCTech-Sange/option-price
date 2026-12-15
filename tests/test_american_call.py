import math
import unittest

from optionprice import Option


class AmericanCallTests(unittest.TestCase):
    def test_immediate_exercise(self):
        call = Option(False, "call", 50, 30, 0.02, 0.25, dv=0.06, t=90)
        self.assertAlmostEqual(call.getPrice(), 20.0)
        self.assertAlmostEqual(call.getPrice("B-S-M", 101), 20.0)

    def test_continuation_can_exceed_both_intrinsic_and_european_value(self):
        call = Option(False, "call", 100, 100, 0.03, 0.2, dv=0.08, t=365)
        european = Option(True, "call", 100, 100, 0.03, 0.2, dv=0.08, t=365)
        value = call.getPrice(iteration=1000)
        self.assertAlmostEqual(value, 5.991, delta=0.01)
        self.assertGreater(value, european.getPrice())

    def test_single_step_tree_includes_the_up_state(self):
        call = Option(False, "call", 100, 100, 0.03, 0.2, dv=0.08, t=365)
        up, down = math.exp(0.2), math.exp(-0.2)
        probability = (math.exp(0.03 - 0.08) - down) / (up - down)
        expected = math.exp(-0.03) * probability * 100 * (up - 1)
        self.assertAlmostEqual(call.getPrice("BT", 1), expected)

    def test_terminal_only_simulation_rejects_early_exercise(self):
        call = Option(False, "call", 50, 30, 0.02, 0.25, dv=0.06, t=90)
        for method in ("MC", "Monte Carlo"):
            with self.assertRaisesRegex(ValueError, "BT"):
                call.getPrice(method, 10)

    def test_non_dividend_call_keeps_closed_form(self):
        call = Option(False, "call", 100, 100, 0.03, 0.2, t=365)
        european = Option(True, "call", 100, 100, 0.03, 0.2, t=365)
        self.assertEqual(call.getPrice(), european.getPrice())

    def test_expiry_and_zero_volatility(self):
        for days, volatility in [(0, 0.25), (90, 0.0)]:
            call = Option(False, "call", 50, 30, 0.02, volatility, dv=0.06, t=days)
            self.assertAlmostEqual(call.getPrice(), 20.0)

    def test_tree_exercise_style_for_puts(self):
        american = Option(False, "put", 50, 100, 0.05, 0.2, t=365)
        european = Option(True, "put", 50, 100, 0.05, 0.2, t=365)
        self.assertAlmostEqual(american.getPrice("BT", 101), 50.0)
        self.assertAlmostEqual(european.getPrice("Binomial Tree", 101),
                               european.getPrice(), delta=0.01)
