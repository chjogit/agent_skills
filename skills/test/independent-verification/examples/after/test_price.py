import unittest

from price import discounted


class DiscountTest(unittest.TestCase):
    def test_rounds_half_up_to_100_won(self):
        self.assertEqual(discounted(33000, 15), 28100)   # 28,050 -> 28,100

    def test_full_discount_is_free(self):
        self.assertEqual(discounted(33000, 100), 0)

    def test_rejects_over_100_percent(self):
        with self.assertRaises(ValueError):
            discounted(33000, 120)


if __name__ == "__main__":
    unittest.main()
