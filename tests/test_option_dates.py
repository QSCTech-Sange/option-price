from datetime import date
import unittest

from optionprice import Option


class OptionDateTest(unittest.TestCase):
    def test_equivalent_dates(self):
        for start, end in [
            ('2008-2-14', '2008-3-14'),
            ('2008-02-14', '2008-03-14'),
            (date(2008, 2, 14), date(2008, 3, 14)),
            ('2008-2-1', '2008-3-1'),
        ]:
            opt = Option(False, 'call', 120, 100, 0.05, 0.01,
                         start=start, end=end)
            self.assertAlmostEqual(opt.t, 29 / 365)

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            Option(False, 'call', 120, 100, 0.05, 0.01,
                   start='2008-2-30', end='2008-3-14')
