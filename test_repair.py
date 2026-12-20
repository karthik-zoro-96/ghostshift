import unittest
from repair import validate

class Expressions(unittest.TestCase):
    def test_supported(self):
        for arg, expr in [('units','(units + 11) // 12'),('code','code.strip().upper()'),('total','total >= 500')]:
            self.assertEqual(validate(expr,arg),expr)

    def test_rejected(self):
        for expr in ['other', 'total ** 10','total.foo()', 'total + 10001', 'total\n + 1', 'sum(total)']:
            with self.assertRaises(ValueError):
                validate(expr,'total')
