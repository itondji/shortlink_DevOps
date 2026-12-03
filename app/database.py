"""Connexion à la base de données.

L'URL de la base vient de la variable d'environnement DATABASE_URL :
- en local (par défaut) : un fichier SQLite, aucune installation requise ;
- en production / Docker : postgresql+psycopg2://user:pass@host:5432/shortlink
"""

import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./shortlink.db")

# SQLite a besoin de cette option quand FastAPI utilise plusieurs threads.
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Dépendance FastAPI : ouvre une session par requête, la ferme ensuite."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
