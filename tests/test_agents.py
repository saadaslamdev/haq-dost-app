import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import llm  # noqa: E402
from agents import Fact, Facts, apply_facts, choose_questions, explain, interview, save_answer  # noqa: E402
from matcher import load_schemes, match_family  # noqa: E402
from models import Family, Household, Member  # noqa: E402
from pydantic import ValidationError  # noqa: E402

TODAY = date(2026, 12, 20)


def fact(person, field, value, quote):
    return Fact(person=person, field=field, value=value, quote=quote)


class ModelTests(unittest.TestCase):
    def test_bad_values_are_rejected(self):
        for model, data in [(Household, {"monthly_income": -1}), (Household, {"plot_marla": -1}),
                            (Member, {"id": "self", "age": -1}), (Member, {"id": "self", "last_exam_percent": 101}),
                            (Member, {"id": "<b>x"})]:
            with self.subTest(data=data), self.assertRaises(ValidationError):
                model(**data)

    def test_baby_age(self):
        self.assertEqual(Member(id="son_1", age_months=14).age, 1)


class InterviewTests(unittest.TestCase):
    message = "Main Multan se hoon. Aamdani 25 hazar hai. Mera beta 20 saal ka hai."

    def test_facts_are_merged_and_known_values_kept(self):
        family = Family(household={"receives_bisp": True}, members=[{"id": "son_1", "gender": "male"}])
        result = interview(family, self.message, ask=lambda *_: Facts(facts=[
            fact("household", "province", "punjab", "Multan se"),
            fact("household", "monthly_income", "25,000", "25 hazar"),
            fact("son_1", "age", "20", "beta 20 saal"),
        ]))
        self.assertEqual(result.household.monthly_income, 25000)
        self.assertTrue(result.household.receives_bisp)
        self.assertEqual((result.member("son_1").gender, result.member("son_1").age), ("male", 20))
        self.assertIsNone(result.member("son_1").disability)
        self.assertIsNone(family.household.province)

    def test_invented_or_invalid_facts_are_dropped(self):
        result = apply_facts(Family(), [
            fact("self", "disability", "true", "main mazoor hoon"),
            fact("self", "age", "42", ""),
            fact("son_1", "age", "twenty", "20 saal"),
            fact("household", "age", "20", "20 saal"),
            fact("Bad Id!", "age", "20", "20 saal"),
        ], self.message)
        self.assertEqual(result, Family())


    def test_small_spelling_slips_are_allowed_but_not_in_numbers_or_sensitive_facts(self):
        message = "میں ملتان سے ہوں۔ میری عمر 42 سال ہے۔ میں مزدور ہوں۔"
        result = apply_facts(Family(), [
            fact("household", "province", "punjab", "ملان"),
            fact("self", "age", "43", "میری عمر 43 سال ہے"),
            fact("self", "disability", "true", "معذور ہوں"),
            fact("household", "owns_plot", "true", "ہمارا اپنا پلاٹ ہے"),
        ], message)
        self.assertEqual(result, Family(household={"province": "punjab"}))


    def test_gender_from_id_and_misfiled_household_fields(self):
        message = "shohar 45000 kamate hain, humein BISP milta hai, beta 9 saal ka hai"
        family = apply_facts(Family(), [
            Fact(person="husband", field="monthly_income", value="45000", quote="45000 kamate hain"),
            Fact(person="husband", field="receives_bisp", value="true", quote="BISP milta hai"),
            Fact(person="son_1", field="age", value="9", quote="9 saal"),
        ], message)
        self.assertIsNone(family.household.monthly_income)
        self.assertTrue(family.household.receives_bisp)
        self.assertEqual(family.member("son_1").gender, "male")


class QuestionTests(unittest.TestCase):
    def ask(self, family, declined=frozenset(), limit=100):
        matches = match_family(family.model_dump(), load_schemes(), TODAY)
        return choose_questions(family, matches, declined, limit)

    def test_basics_come_first_and_limit_applies(self):
        self.assertEqual(self.ask(Family(members=[{"id": "self"}]), limit=3),
                         [("household.province", [None]), ("member.age", ["self"]), ("member.gender", ["self"])])

    def test_declined_question_is_not_repeated(self):
        family = Family(members=[{"id": "self"}])
        self.assertNotIn("household.province", dict(self.ask(family, {(None, "household.province")})))

    def test_girls_are_not_asked_about_pregnancy(self):
        family = Family(household={"province": "punjab", "receives_bisp": True},
                        members=[{"id": "daughter_1", "gender": "female", "age": 16},
                                 {"id": "self", "gender": "female", "age": 40}])
        self.assertEqual(dict(self.ask(family))["member.pregnant_or_lactating"], ["self"])

    def test_answers_are_saved_and_checked(self):
        family = Family(members=[{"id": "self"}])
        self.assertEqual(save_answer(family, "self", "member.age", 30).member("self").age, 30)
        with self.assertRaises(ValidationError):
            save_answer(family, None, "household.monthly_income", -5)


class ExplainTests(unittest.TestCase):
    scheme = next(s for s in load_schemes() if s["id"] == "hec_need_based")
    match = {"status": "check_official", "member_id": "son_1"}
    family = Family(members=[{"id": "son_1", "age": 20, "education_level": "undergraduate"}])

    def run_with(self, text):
        return explain(self.match, self.scheme, self.family, ask=lambda *_: text)

    def test_safe_text_is_kept(self):
        self.assertIsNotNone(self.run_with("The office must confirm. It pays Rs. 6,000 per month."))

    def test_promises_and_invented_numbers_are_rejected(self):
        self.assertIsNone(self.run_with("Congratulations, you are approved."))
        self.assertIsNone(self.run_with("It pays Rs. 9,000 per month."))
        self.assertIsNone(self.run_with("ہر ماہ ۹۰۰۰ روپے ملیں گے"))

    def test_ai_failure_returns_none(self):
        def fail(*_):
            raise llm.LLMError("offline")
        self.assertIsNone(explain(self.match, self.scheme, self.family, ask=fail))


if __name__ == "__main__":
    unittest.main()
