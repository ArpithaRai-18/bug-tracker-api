def make(client, title="Login fails", severity="high", **extra):
    return client.post("/api/bugs", json={"title": title, "severity": severity, **extra})


def test_health(client):
    assert client.get("/api/health").json == {"status": "ok"}


def test_create_and_get(client):
    r = make(client, description="500 on submit")
    assert r.status_code == 201
    bug_id = r.json["id"]
    assert client.get(f"/api/bugs/{bug_id}").json["title"] == "Login fails"


def test_validation(client):
    assert client.post("/api/bugs", json={}).status_code == 400
    assert make(client, severity="urgent").status_code == 400


def test_list_filter(client):
    make(client, "a", "low")
    make(client, "b", "critical")
    assert len(client.get("/api/bugs").json) == 2
    assert len(client.get("/api/bugs?severity=critical").json) == 1


def test_update_and_delete(client):
    bug_id = make(client).json["id"]
    r = client.patch(f"/api/bugs/{bug_id}", json={"status": "resolved"})
    assert r.json["status"] == "resolved"
    assert client.patch(f"/api/bugs/{bug_id}", json={"status": "bad"}).status_code == 400
    assert client.delete(f"/api/bugs/{bug_id}").status_code == 204
    assert client.get(f"/api/bugs/{bug_id}").status_code == 404


def test_next_bug_uses_triage(client):
    make(client, "minor", "low")
    top = make(client, "outage", "critical").json["id"]
    make(client, "medium one", "medium")
    assert client.get("/api/bugs/next").json["id"] == top


def test_next_bug_none_open(client):
    assert client.get("/api/bugs/next").status_code == 404


def test_summarize_fallback(client):
    bug_id = make(client, description="App crashes. Steps: click save.").json["id"]
    r = client.post(f"/api/bugs/{bug_id}/summarize")
    assert r.status_code == 200 and r.json["source"] == "rule-based"
