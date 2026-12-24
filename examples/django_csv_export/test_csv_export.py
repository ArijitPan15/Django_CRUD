"""Tests for the dependency-free CSV export helper."""

import csv
from io import StringIO
import unittest

from csv_export import build_csv


class BuildCsvTests(unittest.TestCase):
    def test_writes_header_and_preserves_column_order(self):
        result = build_csv(
            [{"name": "Ada", "score": 10}],
            ["score", "name"],
        )
        rows = list(csv.reader(StringIO(result)))
        self.assertEqual(rows, [["score", "name"], ["10", "Ada"]])

    def test_missing_values_become_empty_cells(self):
        result = build_csv([{"name": "Ada"}], ["name", "email"])
        rows = list(csv.reader(StringIO(result)))
        self.assertEqual(rows[1], ["Ada", ""])

    def test_rejects_unexpected_keys(self):
        with self.assertRaises(ValueError):
            build_csv([{"name": "Ada", "secret": "x"}], ["name"])

    def test_protects_spreadsheet_formula_prefixes(self):
        result = build_csv(
            [{"name": " =HYPERLINK(\"https://example.com\")"}],
            ["name"],
        )
        rows = list(csv.reader(StringIO(result)))
        self.assertTrue(rows[1][0].startswith("'"))

    def test_can_disable_formula_protection(self):
        result = build_csv([{"value": "=1+1"}], ["value"], excel_safe=False)
        rows = list(csv.reader(StringIO(result)))
        self.assertEqual(rows[1][0], "=1+1")

    def test_rejects_empty_or_duplicate_headers(self):
        with self.assertRaises(ValueError):
            build_csv([], [])
        with self.assertRaises(ValueError):
            build_csv([], ["name", "name"])


if __name__ == "__main__":
    unittest.main()
