import sys
import unittest
from datetime import date
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from documents import BLANK, DRAFT_LINE, build_draft, checklist, draft_details  # noqa: E402
from matcher import load_schemes  # noqa: E402
from models import HOUSEHOLD_FIELDS, MEMBER_FIELDS, Family  # noqa: E402
from texts import FIELDS, SCHEMES_UR  # noqa: E402

SCHEMES = {s["id"]: s for s in load_schemes()}


def read_pages(*args):
    return [page.extract_text() for page in PdfReader(BytesIO(build_draft(*args))).pages]


class DocumentTests(unittest.TestCase):
    def test_checklist(self):
        self.assertEqual(checklist(SCHEMES["hec_need_based"], {0, 2}), ([0, 2], [1, 3]))

    def test_every_scheme_makes_a_marked_draft(self):
        family = Family(members=[{"id": "son_1", "age": 20}])
        for scheme in SCHEMES.values():
            for text in read_pages(scheme, family, "son_1", set(), date(2026, 12, 20)):
                with self.subTest(scheme=scheme["id"]):
                    self.assertIn(DRAFT_LINE, text)

    def test_unknown_values_stay_blank_and_unused_details_are_left_out(self):
        family = Family(household={"monthly_income": 25000},
                        members=[{"id": "son_1", "education_level": "undergraduate", "disability": True}])
        scheme = SCHEMES["hec_need_based"]
        self.assertEqual(dict(draft_details(scheme, family, "son_1")), {
            "member.education_level": "undergraduate", "member.institution_type": None, "member.self_finance": None})
        text = "".join(read_pages(scheme, family, "son_1", set()))
        self.assertIn("University (bachelor's)", text)
        # Four handwritten fields, two unknown details and the signature.
        self.assertEqual(text.count(BLANK), 7)
        self.assertNotIn("Disability", text)
        self.assertNotIn("25000", text)


class TextTests(unittest.TestCase):
    def test_urdu_covers_every_scheme_document_and_field(self):
        self.assertEqual(set(SCHEMES_UR), set(SCHEMES))
        for scheme_id, scheme in SCHEMES.items():
            self.assertEqual(len(SCHEMES_UR[scheme_id]["documents"]), len(scheme["documents"]), scheme_id)
        self.assertEqual(set(FIELDS), set(HOUSEHOLD_FIELDS + MEMBER_FIELDS))


if __name__ == "__main__":
    unittest.main()
