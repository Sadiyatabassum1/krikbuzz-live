from fastapi.testclient import TestClient
from main import app

def auth(c, email="a@x.com"):
    r = c.post("/api/auth/signup", json={"email": email, "password": "secret1", "name": "A"})
    return {"Authorization": "Bearer " + r.json()["token"]}

def test_contract():
    with TestClient(app) as c:
        assert c.get("/api/health").json() == {"status": "ok"}
        h, base = auth(c), "/api/matches/demo"
        pick = {"innings": 1, "over": 1, "bucket": "0-5"}
        assert c.post(base + "/predictions", json=pick, headers=h).status_code == 200
        assert c.post(base + "/predictions", json=pick, headers=h).status_code == 409
        assert c.post(base + "/simulate", headers=h).status_code == 403
        assert c.post(base + "/chat", json={"text": "you idiot"}, headers=h).status_code == 422
        codes = [c.post(base + "/chat", json={"text": "go"}, headers=h).status_code for _ in range(5)]
        assert codes[-1] == 429
        assert "only answer" in c.post(base + "/ask", json={"question": "Who will win?"}, headers=h).json()["answer"]
        t = c.post("/api/auth/login", json={"email": "admin@x.com", "password": "secret1"}).json()["token"]
        for _ in range(2):
            assert c.post(base + "/simulate", headers={"Authorization": "Bearer " + t}).status_code == 200
        assert [b["seq"] for b in c.get(base + "/balls?since=1").json()["balls"]] == [2]
        with c.websocket_connect("/ws?matchId=demo&since=0") as ws:
            assert [ws.receive_json()["seq"], ws.receive_json()["seq"]] == [1, 2]
