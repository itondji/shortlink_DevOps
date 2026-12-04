![CI](https://github.com/itondji/shortlink_DevOps/actions/workflows/ci.yml/badge.svg)

# ShortLink

Raccourcisseur d'URL (FastAPI + SQLAlchemy). Projet support d'apprentissage DevOps.

| Méthode | Route           | Rôle                                             |
|---------|-----------------|--------------------------------------------------|
| POST    | `/shorten`      | `{"url": "..."}` → `{"code", "short_url"}`       |
| GET     | `/{code}`       | Redirection 307 + incrémente le compteur de clics |
| GET     | `/stats/{code}` | URL d'origine, clics, date de création           |
| GET     | `/health`       | `{"status": "ok"}` si l'app et la base répondent |

## Lancer en local

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8080
```

Puis ouvrir http://localhost:8080 (formulaire) ou http://localhost:8080/docs (API).

## Tests

```bash
pytest -v
```

## Configuration (variables d'environnement)

| Variable       | Défaut                     | Exemple PostgreSQL                                          |
|----------------|----------------------------|-------------------------------------------------------------|
| `DATABASE_URL` | `sqlite:///./shortlink.db` | `postgresql+psycopg2://shortlink:secret@localhost:5432/shortlink` |
| `BASE_URL`     | URL de la requête          | `https://sl.mondomaine.fr`                                  |
