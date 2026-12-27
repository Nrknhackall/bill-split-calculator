import unittest
from io import StringIO
from decimal import Decimal
from unittest.mock import patch

from bill_split_calculator import calculate, main


class BillSplitTests(unittest.TestCase):
    def test_exact_split(self):
        result = calculate("12.00", 3)
        self.assertEqual(result["shares"], (Decimal("4.00"),) * 3)

    def test_remainder_cent_allocation(self):
        result = calculate("10.00", 3)
        self.assertEqual(result["shares"], (Decimal("3.34"), Decimal("3.33"), Decimal("3.33")))
        self.assertEqual(sum(result["shares"]), result["total"])

    def test_tax_and_tip(self):
        result = calculate("10.00", 2, "8.25", "20")
        self.assertEqual(result["tax"], Decimal("0.83"))
        self.assertEqual(result["tip"], Decimal("2.00"))
        self.assertEqual(result["total"], Decimal("12.83"))

    def test_invalid_people_or_negative_rate(self):
        with self.assertRaisesRegex(ValueError, "at least 1"):
            calculate("10", 0)
        with self.assertRaisesRegex(ValueError, "negative"):
            calculate("10", 2, tax_rate="-1")

    def test_invalid_amount(self):
        with self.assertRaisesRegex(ValueError, "valid decimal"):
            calculate("ten", 2)

    def test_extreme_amount_returns_clear_api_error(self):
        with self.assertRaisesRegex(ValueError, "supported decimal precision"):
            calculate("1e100", 2)

    def test_cli_reports_extreme_amount_without_traceback(self):
        error = StringIO()
        with patch("sys.stderr", error):
            self.assertEqual(main(["1e100", "2"]), 2)
        self.assertIn("supported decimal precision", error.getvalue())


if __name__ == "__main__":
    unittest.main()
