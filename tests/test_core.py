import unittest

from aicostlens.core import calculate


RATES = {
    "_metadata": {"as_of": "2026-12-03"},
    "m": {"input_usd_per_million": "1", "output_usd_per_million": "2"},
}


class TestCosts(unittest.TestCase):
    def test_exact_decimal_breakdown_and_unpriced_rows(self):
        result = calculate([
            {"model": "m", "input_tokens": 1_000_000, "output_tokens": 500_000},
            {"model": "unknown", "input_tokens": 1},
        ], RATES)
        self.assertEqual(result["total_usd"], "2.000000")
        self.assertEqual(result["models"]["m"]["input_cost_usd"], "1.000000")
        self.assertEqual(result["models"]["m"]["output_cost_usd"], "1.000000")
        self.assertEqual(result["unpriced_models"], ["unknown"])
        self.assertEqual(result["unpriced_records"], 1)

    def test_negative_nan_and_fractional_tokens_rejected(self):
        for value in (-1, "NaN", 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                calculate([{"model": "m", "input_tokens": value}], RATES)

    def test_incomplete_pricing_is_not_silently_guessed(self):
        with self.assertRaisesRegex(ValueError, "incomplete pricing"):
            calculate([{"model": "m", "input_tokens": 1}], {"m": {"input_usd_per_million": 1}})

    def test_invalid_container_or_row_rejected(self):
        with self.assertRaises(ValueError):
            calculate({}, RATES)
        with self.assertRaisesRegex(ValueError, "row 1"):
            calculate(["not-an-object"], RATES)

    def test_empty_input_has_zero_total(self):
        result = calculate([], RATES)
        self.assertEqual(result["total_usd"], "0.000000")
        self.assertEqual(result["models"], {})


if __name__ == "__main__":
    unittest.main()
