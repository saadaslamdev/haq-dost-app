import json
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from matcher import load_schemes, match_family, next_questions  # noqa: E402

TODAY = date(2026, 12, 20)
FAMILIES = json.loads((ROOT / "data" / "test_families.json").read_text(encoding="utf-8"))


class MatcherTests(unittest.TestCase):
    def test_expected_results(self):
        for family in FAMILIES:
            found = {f"{m['scheme_id']}:{m['member_id']}": m["status"]
                     for m in match_family(family, load_schemes(), TODAY)}
            for key, expected in family["expected"].items():
                with self.subTest(family=family["id"], match=key):
                    self.assertEqual(found[key], expected)

    def test_missing_income_is_asked(self):
        family = next(f for f in FAMILIES if f["id"] == "F04")
        matches = match_family(family, load_schemes(), TODAY)
        self.assertIn((None, "household.monthly_income"), next_questions(matches, 20))

    def test_deadline_day_is_open_and_next_day_is_closed(self):
        family = next(f for f in FAMILIES if f["id"] == "F03")
        for day, expected in [(date(2027, 1, 29), "check_official"), (date(2027, 1, 30), "closed")]:
            match = next(m for m in match_family(family, load_schemes(), day)
                         if m["scheme_id"] == "peef_intermediate")
            self.assertEqual(match["status"], expected)


if __name__ == "__main__":
    unittest.main()
