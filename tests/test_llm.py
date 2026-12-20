import io
import sys
import unittest
import wave
from pathlib import Path
from unittest.mock import MagicMock, patch

import httpx2 as httpx
from google.genai import errors, types
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import llm  # noqa: E402


class Answer(BaseModel):
    age: int


def reply(text, reason="STOP"):
    return types.GenerateContentResponse(candidates=[types.Candidate(
        finish_reason=reason, content=types.Content(role="model", parts=[types.Part(text=text)]))])


class GeminiTests(unittest.TestCase):
    def setUp(self):
        self.client = MagicMock()
        self.send = self.client.models.generate_content
        patcher = patch("llm._client", return_value=self.client)
        patcher.start().cache_clear = MagicMock()
        self.addCleanup(patcher.stop)

    def test_invalid_json_is_retried_once(self):
        self.send.side_effect = [reply("not json"), reply('{"age": 9}')]
        self.assertEqual(llm.complete_structured("system", "user", Answer).age, 9)
        self.send.side_effect = [reply("{}"), reply("{}")]
        with self.assertRaises(llm.LLMError):
            llm.complete_structured("system", "user", Answer)

    def test_silence_returns_no_words(self):
        self.send.return_value = reply("NO_SPEECH")
        self.assertEqual(llm.transcribe(b"audio"), "")
        part = self.send.call_args.kwargs["contents"][0]
        self.assertEqual((part.inline_data.data, part.inline_data.mime_type), (b"audio", "audio/wav"))

    def test_silent_recording_is_not_sent(self):
        for level, sends in ((0, 0), (5000, 1)):
            data = io.BytesIO()
            with wave.open(data, "wb") as recording:
                recording.setparams((1, 2, 16000, 0, "NONE", ""))
                recording.writeframes(level.to_bytes(2, "little") * 16000)
            self.send.return_value = reply("words")
            self.assertEqual(llm.transcribe(data.getvalue()), "words" if sends else "")
            self.assertEqual(self.send.call_count, sends)

    def test_hindi_script_is_rewritten_in_urdu(self):
        self.send.side_effect = [reply("मेरी उम्र 30 साल है"), reply("میری عمر 30 سال ہے")]
        self.assertEqual(llm.transcribe(b"not a wav"), "میری عمر 30 سال ہے")

    def test_problems_become_friendly_errors(self):
        def api(code, message="problem"):
            return errors.APIError(code, {"error": {"code": code, "message": message, "status": "X"}})
        cases = [(api(400, "API key not valid."), "not accepted"), (api(403), "not accepted"), (api(404), "not found"),
                 (api(429), "limit"), (api(503), "503"), (httpx.ConnectError("down"), "internet")]
        for error, words in cases:
            with self.subTest(words=words):
                self.send.side_effect = error
                with self.assertRaisesRegex(llm.LLMError, words):
                    llm.complete_text("system", "user")

    def test_blocked_and_cut_off_replies_are_not_used(self):
        for reason, words in (("SAFETY", "declined"), ("MAX_TOKENS", "cut off")):
            self.send.return_value = reply("partial", reason)
            with self.assertRaisesRegex(llm.LLMError, words):
                llm.complete_text("system", "user")


if __name__ == "__main__":
    unittest.main()
