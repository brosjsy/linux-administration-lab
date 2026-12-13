from decimal import Decimal
import tempfile
from pathlib import Path
import unittest

from capstones.error_budget import measure
from lab.databases.sqlite_audit import audit


class CapstoneTest(unittest.TestCase):
    def test_budget_boundary(self):
        target = Decimal("99.9")
        self.assertEqual(measure([200] * 999 + [503], target)[-1], 0)
        self.assertEqual(measure([200] * 998 + [503, 500], target)[-1], -1)
        self.assertEqual(measure([200] * 1000, target)[-1], 1)

    def test_bad_evidence(self):
        for rows in ([], [700], [0]):
            with self.assertRaises(ValueError):
                measure(rows, Decimal("99.9"))

    def test_access_review(self):
        with tempfile.TemporaryDirectory() as work:
            audit(Path(work))
