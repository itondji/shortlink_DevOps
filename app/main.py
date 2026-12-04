"""ShortLink : un raccourcisseur d'URL minimaliste."""

import os
import json
import secrets
import string
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy import select, text, update
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Link
from app.schemas import ShortenRequest, ShortenResponse, StatsResponse

ALPHABET = string.ascii_letters + string.digits  # 62 caractères
CODE_LENGTH = 6
# Codes qui entreraient en conflit avec nos propres routes.
RESERVED = {"health", "stats", "docs", "redoc", "shorten", "openapi.json"}
# Si défini (ex. https://sl.mondomaine.fr), sert à construire short_url.
BASE_URL = os.getenv("BASE_URL")

app = FastAPI(title="ShortLink", version="1.0.0")

# Crée la table si elle n'existe pas (suffisant pour ce projet ;
# un vrai projet utiliserait des migrations, ex. Alembic).
Base.metadata.create_all(bind=engine)

INDEX_HTML = (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")


def generate_code() -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home():
    return INDEX_HTML


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(status_code=503, content={"status": "error", "database": "unreachable"})
    return {"status": "ok"}


@app.post("/shorten", response_model=ShortenResponse, status_code=201)
def shorten(payload: ShortenRequest, request: Request, db: Session = Depends(get_db)):
    # On tire un code au hasard jusqu'à en trouver un libre (collision très rare :
    # 62^6 ≈ 56 milliards de combinaisons).
    for _ in range(10):
        code = generate_code()
        if code.lower() in RESERVED:
            continue
        if db.scalar(select(Link.id).where(Link.code == code)) is None:
            break
    else:
        raise HTTPException(status_code=500, detail="Impossible de générer un code unique")

    link = Link(code=code, original_url=str(payload.url))
    db.add(link)
    db.commit()

    base = BASE_URL or str(request.base_url)
    return ShortenResponse(code=code, short_url=f"{base.rstrip('/')}/{code}")


@app.get("/stats/{code}", response_model=StatsResponse)
def stats(code: str, db: Session = Depends(get_db)):
    link = db.scalar(select(Link).where(Link.code == code))
    if link is None:
        raise HTTPException(status_code=404, detail="Lien introuvable")
    return StatsResponse(
        code=link.code,
        original_url=link.original_url,
        clicks=link.clicks,
        created_at=link.created_at,
    )


# Cette route est déclarée EN DERNIER : /{code} attrape tout, donc les routes
# fixes (/health, /docs...) doivent être enregistrées avant elle.
@app.get("/{code}")
def redirect(code: str, db: Session = Depends(get_db)):
    link = db.scalar(select(Link).where(Link.code == code))
    if link is None:
        raise HTTPException(status_code=404, detail="Lien introuvable")
    # Incrément atomique côté base (UPDATE ... SET clicks = clicks + 1) :
    # pas de clic perdu si deux visiteurs arrivent en même temps.
    db.execute(update(Link).where(Link.id == link.id).values(clicks=Link.clicks + 1))
    db.commit()
    return RedirectResponse(url=link.original_url, status_code=307)
