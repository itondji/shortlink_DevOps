LONG_URL = "https://exemple.com/une/page/tres/longue"


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_shorten_returns_code_and_short_url(client):
    r = client.post("/shorten", json={"url": LONG_URL})
    assert r.status_code == 201
    body = r.json()
    assert len(body["code"]) == 6
    assert body["code"].isalnum()
    assert body["short_url"].endswith("/" + body["code"])


def test_shorten_rejects_invalid_url(client):
    r = client.post("/shorten", json={"url": "pas-une-url"})
    assert r.status_code == 422


def test_two_shortens_give_different_codes(client):
    a = client.post("/shorten", json={"url": LONG_URL}).json()["code"]
    b = client.post("/shorten", json={"url": LONG_URL}).json()["code"]
    assert a != b


def test_redirect_and_click_counter(client):
    code = client.post("/shorten", json={"url": LONG_URL}).json()["code"]

    r = client.get(f"/{code}", follow_redirects=False)
    assert r.status_code == 307
    assert r.headers["location"] == LONG_URL

    client.get(f"/{code}", follow_redirects=False)

    stats = client.get(f"/stats/{code}").json()
    assert stats["clicks"] == 2
    assert stats["original_url"] == LONG_URL
    assert "created_at" in stats


def test_unknown_code_returns_404(client):
    assert client.get("/inconnu", follow_redirects=False).status_code == 404
    assert client.get("/stats/inconnu").status_code == 404


def test_home_page(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "ShortLink" in r.text
