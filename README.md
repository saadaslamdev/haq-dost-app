# Haq Dost

Helps families in Pakistan find government schemes and scholarships they may qualify for, then prepares a document checklist and a draft application. Haq Dost is independent and is not a government service.

## Run it

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

Copy `.env.example` to `.env` and add a Gemini key from [Google AI Studio](https://aistudio.google.com/apikey). Without a key, the demo family and manual entry still work.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Test it

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## How it works

| File | Job |
|---|---|
| `app.py` | Screens |
| `agents.py` | Reads the family's message, chooses questions, writes explanations |
| `matcher.py` | Decides eligibility with plain rules, never AI |
| `documents.py` | Checklist and draft PDF |
| `llm.py` | The only file that talks to Google Gemini: speech to text, reading messages, explanations |
| `models.py`, `texts.py` | Profile fields; Urdu and English text |
| `data/` | Scheme rules, Urdu scheme text and test families |

If you change a scheme in `data/schemes.json`, update `data/schemes_ur.json` too.
