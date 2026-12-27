# Krikbuzz Live

## Run
    pip install -r requirements.txt
    uvicorn main:app --port 8000      # open http://localhost:8000
    pytest
    python loadtest.py http://localhost:8000   # 50 clients + reconnect

## Environment variables
| Name | Purpose |
|---|---|
| SECRET | signs login tokens |
| ADMIN_EMAIL, ADMIN_PASSWORD | creates the admin on startup |
| LLM_KEY, LLM_MODEL | Groq key and a model name from its console |
| LLM_URL | optional, any OpenAI-compatible chat endpoint |

Without an LLM key, commentary, answers and moderation use built-in fallbacks.

## Deploy
Use the Dockerfile on a host that does not sleep, with ONE instance and ONE worker.

## Design
- **Reconnect:** the socket subscribes to the live queue first, then replays balls with seq > since, then drains the queue, skipping duplicates.
- **No invented stats:** for "Ask the match" the LLM only picks an intent; SQL supplies every number. Commentary gets one ball's facts only, but its wording is model-generated and is not verified.
- **100,000 fans:** the single process breaks first (connections and fan-out). Next step: several socket instances with Redis pub/sub, one simulator, Postgres, and a cache of recent balls.

## Limits
SQLite storage (lost on redeploy without a persistent disk), one instance, rate limit held in memory.

## Setup with .env
Copy `.env.example` to `.env`, fill it in, then run `uvicorn main:app --env-file .env`. Never commit `.env`.

Free LLM tiers limit requests per minute, so commentary is batched (COMMENT_EVERY, default 12 seconds).

## Test logins
- Fan: fan@krikbuzz.test / fanpass123 (created on startup)
- Admin: set by ADMIN_EMAIL and ADMIN_PASSWORD on the server

## Live demo
https://krikbuzz-live-ap4e.onrender.com

## Feature status
| Feature | Status |
|---|---|
| M1 auth and roles, M2 live feed | Done, automated tests |
|M3 realtime and replay | Done, 50 clients on the live link (latest worst spread 207 ms), no replay gaps  |
| M4 predictions | Done, automated scoring test, checked on live site |
| M5 chat | Done, checked on live site; LLM moderation not separately verified |
| M6 AI | Done, commentary and questions checked with a Groq model |
| M7 UI | Basic mobile page |
| G2 innings summary | Done, seen on live site |
| | G1 Redis | Not done |
| Bonus: PWA offline scorecard | Done | |

## Known limits
- Free Groq tier has a daily request limit; after it, template commentary and keyword answers are used.
- - Data is stored in Neon Postgres when DATABASE_URL is set.
- The demo match pauses when nobody is watching and resumes on the next visit.
- AI commentary is batched; if free AI limits run out, template text is shown..

## AI usage log
| Tool | Used for |
|---|---|
| Claude | Planning, application code, tests, documentation, deployment guidance |
| Groq LLM at runtime | Commentary, question intent, moderation, innings summary |

My own checks: ran the app locally, configured the keys, deployed it on Render, ran the load test and tried the features on the live site.
