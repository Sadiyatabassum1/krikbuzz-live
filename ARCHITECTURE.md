# Architecture

```mermaid
flowchart LR
  Web[Mobile web page] -->|REST| API[FastAPI]
  API -->|/ws| Web
  Sim[Ball simulator] --> DB[(SQLite)]
  Sim --> Hub[In-process hub]
  Hub --> API
  API --> DB
  API -.timeout 5s.-> LLM[LLM API]
  Sim -.background.-> LLM
```

## Data model
| Table | Key columns |
|---|---|
| users | id, email (unique), pw (scrypt), name, role |
| balls | match_id + seq (key), game, innings, over, ball, striker, bowler, runs, extra, wicket, commentary |
| predictions | unique (user_id, match_id, game, innings, over), bucket, points |
| chat | id, match_id, name, text, at |

`game` separates each loop of the demo match while `seq` keeps increasing.

## Flows
- A ball is stored, then broadcast. AI commentary follows as a separate message.
- A socket subscribes, replays seq > since, then sends queued live balls without duplicates.
- A prediction is accepted only for the next over that has not started.

## Trade-offs
- SQLite and one process: simple to run, but cannot scale out and needs a persistent disk.
- Slow clients are disconnected and recover through replay.
- The LLM picks a question's intent; SQL supplies the numbers. Commentary wording is not verified.
- Commentary is batched about every 12 s to fit LLM rate limits, so the AI line arrives after the ball. If moderation is rate limited, only the blocklist applies.
- Commentary skips the LLM when nobody is connected.
- - The live deployment uses Neon Postgres (DATABASE_URL); SQLite is for local runs.
- The simulator pauses when nobody is watching, to stay within free database limits.

## At 100,000 fans
Socket fan-out in one process breaks first. Next: Postgres, one simulator, several socket instances fed by Redis pub/sub, and cached replay.
