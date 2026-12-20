import unittest, shop
class Shop(unittest.TestCase):
    def test_shipping_0(self): self.assertEqual(shop.shipping(499.99), False)
    def test_shipping_1(self): self.assertEqual(shop.shipping(500), True)
    def test_shipping_2(self): self.assertEqual(shop.shipping(501), True)
    def test_coupon_0(self): self.assertEqual(shop.coupon(' save '), 'SAVE')
    def test_coupon_1(self): self.assertEqual(shop.coupon('Hi'), 'HI')
    def test_coupon_2(self): self.assertEqual(shop.coupon(' X'), 'X')
    def test_cartons_0(self): self.assertEqual(shop.cartons(0), 0)
    def test_cartons_1(self): self.assertEqual(shop.cartons(1), 1)
    def test_cartons_2(self): self.assertEqual(shop.cartons(12), 1)
    def test_cartons_3(self): self.assertEqual(shop.cartons(13), 2)
