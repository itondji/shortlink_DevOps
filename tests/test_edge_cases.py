"""Cas limites : chemins d'erreur et configuration."""

import app.main as main
from app.database import get_db

LONG_URL = "https://exemple.com/une/page/tres/longue"


def test_generate_code_format():
    # Test UNITAIRE : une fonction seule, sans API ni base.
    code = main.generate_code()
    assert len(code) == 6
    assert code.isalnum()


def test_short_url_uses_base_url(client, monkeypatch):
    # monkeypatch modifie une valeur le temps d'un test, puis la restaure.
    monkeypatch.setattr(main, "BASE_URL", "https://sl.exemple.fr")
    body = client.post("/shorten", json={"url": LONG_URL}).json()
    assert body["short_url"] == f"https://sl.exemple.fr/{body['code']}"


def test_reserved_code_is_skipped(client, monkeypatch):
    # On FORCE le générateur à sortir d'abord "health" (réservé), puis "abc123".
    codes = iter(["health", "abc123"])
    monkeypatch.setattr(main, "generate_code", lambda: next(codes))
    r = client.post("/shorten", json={"url": LONG_URL})
    assert r.json()["code"] == "abc123"


def test_error_500_when_no_free_code(client, monkeypatch):
    # Le générateur renvoie toujours le même code : le 2e lien ne trouve pas de place.
    monkeypatch.setattr(main, "generate_code", lambda: "abc123")
    assert client.post("/shorten", json={"url": LONG_URL}).status_code == 201
    r = client.post("/shorten", json={"url": LONG_URL})
    assert r.status_code == 500


def test_health_returns_503_when_database_is_down(client):
    # On simule une base en panne avec une fausse session qui plante.
    class BrokenSession:
        def execute(self, *args, **kwargs):
            raise RuntimeError("base injoignable")

    main.app.dependency_overrides[get_db] = lambda: BrokenSession()
    r = client.get("/health")
    assert r.status_code == 503
    assert r.json()["status"] == "error"
