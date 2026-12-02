import unittest
from dataclasses import replace
from model import Inputs, run, cash_break_even, payment, STRUCTURES

class ModelTest(unittest.TestCase):
    def setUp(self):
        self.a = Inputs()
    def test_debt_amortizes(self):
        r = run(self.a, 'owned')
        self.assertAlmostEqual(r['ending_debt'], 0, places=5)
        self.assertAlmostEqual(sum(m['principal'] for m in r['months']), self.a.gpu_count*self.a.gpu_capex*(1-self.a.down_payment), places=5)
    def test_zero_interest(self):
        self.assertEqual(payment(360, 0, 36), 10)
    def test_cashflow_reconciles(self):
        for s in STRUCTURES:
            r = run(self.a, s)
            self.assertAlmostEqual(r['undiscounted_equity_cash'], sum(m['cash_flow'] for m in r['months'])-r['initial_equity'])
    def test_capacity_minimum(self):
        r = run(replace(self.a, utilization=0), 'capacity')
        self.assertAlmostEqual(r['monthly_operating_cost'], self.a.gpu_count*self.a.hours_per_month*self.a.capacity_min_commitment*self.a.capacity_rate_per_gpu_hour)
    def test_break_even(self):
        for s in STRUCTURES:
            u = cash_break_even(self.a, s)
            self.assertAlmostEqual(run(replace(self.a, utilization=u), s)['monthly_cash_flow'], 0, places=4)
    def test_downside(self):
        for s in STRUCTURES:
            self.assertLess(run(replace(self.a, utilization=.35),s)['equity_npv'],run(self.a,s)['equity_npv'])
    def test_invalid(self):
        with self.assertRaises(ValueError):
            run(replace(self.a, utilization=1.1), 'owned')

if __name__ == '__main__':
    unittest.main()
