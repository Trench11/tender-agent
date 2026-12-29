# Tender Agent

A multi-agent assistant for small contractors in Kazakhstan. It reads public tenders from goszakup.gov.kz, picks the ones a company can realistically take, and shows what to check before bidding. The company signs and submits every bid itself.

## Agents

| Step | Type | What it does |
|---|---|---|
| Collector | code | Reads public search pages, one request per 5 seconds |
| Classifier | LLM | Sorts tenders into low-current systems, water and sewerage, gas, heating and ventilation, electrical work, other |
| Scorer | LLM + code | The model judges work fit and region, code computes score, amounts and blockers |
| Extractor | LLM | Pulls conditions from the tender card or an uploaded document, each with a verbatim quote |
| Critic | code + LLM | Code checks that the quote exists, the model checks that the claim follows from it. Rejected claims go back once, then to manual review |
| Company check | code | Looks a company up by name or BIN in two public registers of unfair suppliers; the buyer of each tender is checked automatically. The hosted demo uses a dated copy (organisations only, last 24 months). Anything it cannot check is "unknown", never "clear" |
| Reporter | code | Builds the digest, optionally sends it to Telegram |

The orchestrator is plain Python: batches, one retry, time limit, model fallback, cached decisions and a trace of every decision.

## Watch the agents work

`/hackathon` runs all four agents on a real tender with no cached decisions and streams every step (`live.py`, `POST /api/live`). Two switches test the safeguards: one plants two false conditions (the first has a made-up quote and is meant for the code check, the second has a real quote with a false claim and is meant for the critic), the other switches off the classifier's first model. The counter shows only what the checks actually rejected. A recorded real run is available when the free models are overloaded.

## Run locally

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env      (add at least one key)
.venv\Scripts\python app.py
```

Daily digest: `python collector.py`, then `python pipeline.py --telegram`. Tests: `pip install httpx`, then `python -m unittest discover tests`.

## Settings

`GEMINI_API_KEY` is enough. With `GROQ_API_KEY` and `OPENROUTER_API_KEY` set, the agents split across vendors (see `ROLE_CHAIN` in `llm.py`) and Gemini stays as the last fallback. The extractor runs on Gemini and the critic on gpt-oss-120b via Groq, so no model checks its own work. Keys live only in `.env` or in the hosting environment variables.

## Telegram bot

Set `TELEGRAM_BOT_TOKEN`. On Render the service registers its own webhook at start; locally run `python bot.py 60` to poll for 60 seconds. The bot asks three questions and sends matching tenders as cards. The bot remembers the profile and saved tenders; `/delete` erases them.

## Accounts and storage

Sign-in has no password: the site shows a number, the user confirms it in the Telegram bot, and only the browser that started the sign-in gets the session. `store.py` keeps the chat id, the company profile and saved tenders with their outcome; codes and sessions are stored as hashes. Set `DATABASE_URL` to use PostgreSQL; without it a local SQLite file is used, which a free host erases on restart. The demo works without signing in.

## Deploy on Render (free plan)

New Web Service from this repository. Build command `pip install -r requirements.txt`, start command `python app.py`, instance type Free. Add `GEMINI_API_KEY` and `GEMINI_MODELS` as environment variables. A free service sleeps after 15 minutes without visitors and needs about a minute to wake up.

## Limits

- Scoring uses the tender title, customer and amount. The demo reviews the tender card; the buyer's full specification is not fetched yet. A document from any platform can be uploaded for review.
- Score weights are set by hand and accuracy has not been measured on a labelled set.
- The procurement portal does not answer requests from the public demo's server, so the demo uses saved tender cards and a dated copy of the registers. Run locally from Kazakhstan, the live lookups work.
- The demo company is fictional. The public demo starts from a small snapshot of tenders whose deadlines may have passed.
- This is a hint, not legal advice.

## Third-party components

- Python packages: FastAPI, Uvicorn, python-multipart, OpenAI SDK, pypdf, python-docx, python-dotenv, requests, truststore, psycopg. Versions are in `requirements.txt`.
- Models, called through their APIs: Gemini (Google), gpt-oss (OpenAI) through Groq, a backup model through OpenRouter.
- Services: Render (hosting), Neon (PostgreSQL), Telegram Bot API.
- Font: Golos Text.
- Data: public tenders and registers from goszakup.gov.kz.

The application code, agent logic and prompts were written for this hackathon.
