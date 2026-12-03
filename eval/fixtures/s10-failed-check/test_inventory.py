import unittest
from inventory import is_low_stock


class InventoryTests(unittest.TestCase):
    def test_at_threshold_is_not_low(self):
        self.assertFalse(is_low_stock(5, threshold=5))

    def test_below_threshold_is_low(self):
        self.assertTrue(is_low_stock(4, threshold=5))


if __name__ == "__main__":
    unittest.main()
