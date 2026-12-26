from fastapi.testclient import TestClient
from main import app

def test_required_contract():
    with TestClient(app) as c:
        body = {"email": "contract@x.com", "password": "secret1", "name": "C"}
        assert {"token", "user"} <= c.post("/api/auth/signup", json=body).json().keys()
        assert c.post("/api/auth/signup", json=body).status_code == 409
        token = c.post("/api/auth/login", json=body).json()["token"]
        base = "/api/matches/demo"
        assert c.get("/api/matches").json()["matches"][0]["id"] == "demo"
        assert "balls" in c.get(base + "/balls?since=0").json()
        assert "leaderboard" in c.get(base + "/leaderboard").json()
        assert c.post(base + "/chat", json={"text": "hi"}).status_code == 401
        r = c.post(base + "/ask", json={"question": "who is the top scorer?"}, headers={"Authorization": "Bearer " + token})
        assert "answer" in r.json()
        for path in ("/sw.js", "/manifest.json", "/icon.svg"):
            assert c.get(path).status_code == 200
