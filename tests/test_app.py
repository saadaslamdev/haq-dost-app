import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import llm  # noqa: E402
from agents import Fact, Facts  # noqa: E402
from texts import UI  # noqa: E402


class AppTests(unittest.TestCase):
    def start(self, language="English"):
        self.app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
        self.app.radio(key="lang").set_value(language).run()
        self.column = 1 if language == "English" else 0

    def click(self, key):
        next(b for b in self.app.button if b.label == UI[key][self.column]).click().run()
        self.assertFalse(self.app.exception)

    def page(self):
        return "\n".join(m.value for m in self.app.markdown)

    def test_demo_journey_without_ai_in_both_languages(self):
        for language in ("English", "اردو"):
            with self.subTest(language=language), patch("llm._client", side_effect=AssertionError("AI was called")):
                self.start(language)
                self.click("demo")
                self.click("confirm")
                self.assertIn(UI["may_qualify"][self.column] + " (2)", self.page())
                self.click("prepare")
                self.assertEqual(self.app.session_state["step"], 3)

    def test_message_needs_consent_then_fills_the_profile(self):
        reply = Facts(facts=[Fact(person="daughter_1", field="age", value="9", quote="daughter is 9")])
        self.start()
        self.app.text_area(key="message_0").set_value("My daughter is 9").run()
        with patch("llm.complete_structured", return_value=reply) as ask:
            self.click("continue")
            ask.assert_not_called()
            self.app.checkbox(key="consent_0").check().run()
            self.click("continue")
        self.assertEqual(self.app.session_state["family"].member("daughter_1").age, 9)
        self.assertEqual(self.app.session_state["step"], 1)

    def test_ai_failure_is_friendly(self):
        self.start()
        self.app.text_area(key="message_0").set_value("My daughter is 9").run()
        self.app.checkbox(key="consent_0").check().run()
        with patch("llm.complete_structured", side_effect=llm.LLMError("offline")):
            self.click("continue")
        self.assertEqual(self.app.error[0].value, UI["ai_problem"][1])

    def record(self, **transcribe):
        self.start()
        self.app.checkbox(key="consent_0").check().run()
        self.app.text_area(key="message_0").set_value("میں لاہور سے ہوں۔").run()
        self.app.get("audio_input")[0].set_value(("voice.wav", b"RIFF-test", "audio/wav")).run()
        with patch("llm.transcribe", **transcribe) as ask:
            self.click("to_text")
        ask.assert_called_once_with(b"RIFF-test", "audio/wav")
        return self.app.text_area(key="message_0").value

    def test_voice_is_added_to_the_message_for_checking(self):
        self.assertEqual(self.record(return_value="میری بیٹی 9 سال کی ہے۔"), "میں لاہور سے ہوں۔\nمیری بیٹی 9 سال کی ہے۔")
        self.assertEqual(self.app.session_state["step"], 0)

    def test_voice_problems_keep_the_typed_message(self):
        for outcome, notice in (({"return_value": ""}, "no_speech"),
                                ({"side_effect": llm.LLMError("offline")}, "voice_problem")):
            with self.subTest(notice=notice):
                self.assertEqual(self.record(**outcome), "میں لاہور سے ہوں۔")
                self.assertEqual(self.app.warning[0].value, UI[notice][1])

    def test_questions_without_ai(self):
        self.start()
        self.click("manual")
        form = self.app.get("form")[0]
        form.selectbox[0].set_value("punjab")
        form.number_input[0].set_value(30)
        self.click("save_answers")
        family = self.app.session_state["family"]
        self.assertEqual((family.household.province, family.member("self").age), ("punjab", 30))
        # Gender was left as "Not known", so it is not asked again.
        self.assertIn(("self", "member.gender"), self.app.session_state["declined"])

    def test_delete_clears_everything(self):
        self.start()
        self.click("demo")
        self.click("delete")
        self.assertEqual(self.app.session_state["family"].members, [])


if __name__ == "__main__":
    unittest.main()
