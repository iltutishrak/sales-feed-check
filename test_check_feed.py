import tempfile
import unittest
from pathlib import Path

from check_feed import audit


class FeedTests(unittest.TestCase):
    def run_audit(self, counts, sales):
        with tempfile.TemporaryDirectory() as root:
            manifest, feed = (Path(root) / name for name in ("manifest", "feed"))
            manifest.write_text("store,date,expected_records\n" + counts)
            feed.write_text("store,date,sale_id\n" + sales)
            return list(audit(manifest, feed))

    def test_documented_example(self):
        root = Path(__file__).parent
        rows = list(audit(root / "example-manifest.csv", root / "example-sales.csv"))
        self.assertEqual([(r[0], r[2:]) for r in rows], [
            ("Downtown", (3, 2, "PARTIAL")),
            ("Harbor", (0, 0, "OK")),
            ("Midtown", (2, 0, "MISSING")),
        ])

    def test_complete_and_extra_and_unexpected(self):
        day = "2026-06-01"
        rows = self.run_audit(f"A,{day},1\nB,{day},0\n",
                              f"A,{day},1\nB,{day},1\nC,{day},1\n")
        self.assertEqual([r[-1] for r in rows], ["OK", "EXCESS", "UNEXPECTED"])

    def test_replayed_transaction_is_not_counted_twice(self):
        row = "A,2026-06-01,123\n"
        with self.assertRaisesRegex(ValueError, "Duplicate sale ID"):
            self.run_audit("A,2026-06-01,2\n", row + row)


if __name__ == "__main__":
    unittest.main()
