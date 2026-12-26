import asyncio, main

def test_batched_commentary(monkeypatch):
    calls, sent = [], []
    async def fake(system, user):
        calls.append(1)
        return "7001: Dot ball.\n7002: Four runs."
    monkeypatch.setenv("COMMENT_EVERY", "0.05")
    monkeypatch.setattr(main, "llm", fake)
    monkeypatch.setattr(main, "publish", lambda mid, m: sent.append(m["seq"]))
    monkeypatch.setitem(main.clients, "demo", {object()})
    ball = dict(striker="A", bowler="B", runs=0, extra="", wicket=0, over=1, ball=1)
    async def play():
        await asyncio.gather(main.comment({**ball, "seq": 7001}), main.comment({**ball, "seq": 7002}))
    asyncio.run(play())
    assert len(calls) == 1 and sent == [7001, 7002]
