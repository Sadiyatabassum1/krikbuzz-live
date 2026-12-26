"""Usage: python loadtest.py http://localhost:8000  (50 clients, then a reconnect check)"""
import asyncio, json, sys, time
import httpx, websockets

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
WS = URL.replace("http", "ws", 1) + "/ws?matchId=demo&since="

async def balls(since, count):
    got = []
    async with websockets.connect(WS + str(since)) as ws:
        while len(got) < count:
            m = json.loads(await asyncio.wait_for(ws.recv(), 20))
            if m["type"] == "ball": got.append((m["seq"], time.monotonic()))
    return got

async def main():
    async with httpx.AsyncClient() as c:
        start = (await c.get(URL + "/api/matches")).json()["matches"][0]["last_seq"]
    results = await asyncio.gather(*[balls(start, 5) for _ in range(50)])
    seqs = [[s for s, _ in r] for r in results]
    assert all(s == seqs[0] for s in seqs), "clients received different balls"
    spread = max(max(r[i][1] for r in results) - min(r[i][1] for r in results) for i in range(5))
    print(f"50 clients got the same 5 balls; worst spread between clients {spread*1000:.0f} ms")
    last = seqs[0][-1]
    await asyncio.sleep(10)
    again = [s for s, _ in await balls(last, 5)]
    assert again == list(range(last + 1, last + 6)), again
    print("reconnect replay: no gaps or duplicates", again)

asyncio.run(main())
