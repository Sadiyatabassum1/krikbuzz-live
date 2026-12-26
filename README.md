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

## Feature status
| Feature | Status |
|---|---|
| M1 auth and roles, M2 live feed | Done, automated tests |
| M3 realtime and replay | Done, 50-client local test |
| M4 predictions | Done, tests for locking and scoring |
| M5 chat | Done; rate limit and blocklist tested, LLM moderation untested |
| M6 AI | Done with fallbacks; not yet tested with a real key |
| M7 UI | Basic mobile page |
| G2 innings summary | Done, untested |
| G1 Redis, bonuses | Not done |

## AI usage log
| Tool | Used for |
|---|---|
| Claude | Time estimates and planning; generated the application code, tests, load test and documentation |
| LLM at runtime | Commentary, question intent, moderation, innings summary |

My own changes and checks: (fill in before submitting)
