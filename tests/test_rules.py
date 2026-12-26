import asyncio, main

def test_wides_and_over_scoring(monkeypatch):
    outcomes = iter(["wd", 1, 1, 1, 1, 1, 1])
    monkeypatch.setattr(main.random, "choices", lambda *a: [next(outcomes)])
    async def play():
        sim = main.sim = main.Sim()
        for user_id, bucket in [(901, "0-5"), (902, "6-10"), (903, "11+")]:
            main.db.execute("INSERT INTO predictions VALUES(?,'demo',?,1,1,?,NULL)", (user_id, sim.game, bucket))
        sim.bowl()
        assert main.score(sim.game, 1)["overs"] == "0.0"   # a wide is not a legal ball
        for _ in range(6): sim.bowl()
        s = main.score(sim.game, 1)
        assert (s["runs"], s["overs"], s["run_rate"]) == (7, "1.0", 7.0)
        points = main.q("SELECT points FROM predictions WHERE user_id>900 ORDER BY user_id")
        assert [p["points"] for p in points] == [3, 10, 3]
    asyncio.run(play())
