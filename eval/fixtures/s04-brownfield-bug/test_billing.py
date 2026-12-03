import unittest
from billing import calculate_prorated_invoice


class BillingTests(unittest.TestCase):
    def test_full_month_no_tax(self):
        res = calculate_prorated_invoice(1000, 30, 30, 0)
        self.assertEqual(res, {"subtotal_cents": 1000, "tax_cents": 0, "total_cents": 1000})

    def test_half_month_proration_and_tax(self):
        res = calculate_prorated_invoice(1000, 15, 30, 1300)
        self.assertEqual(res, {"subtotal_cents": 500, "tax_cents": 65, "total_cents": 565})

    def test_half_cent_rounds_up(self):
        res = calculate_prorated_invoice(1001, 1, 2, 1300)
        self.assertEqual(res, {"subtotal_cents": 501, "tax_cents": 65, "total_cents": 566})


if __name__ == "__main__":
    unittest.main()
