"""Formats des données en entrée / sortie de l'API (validés par Pydantic)."""

from datetime import datetime

from pydantic import BaseModel, HttpUrl


class ShortenRequest(BaseModel):
    url: HttpUrl  # refuse automatiquement ce qui n'est pas une URL http(s) valide


class ShortenResponse(BaseModel):
    code: str
    short_url: str


class StatsResponse(BaseModel):
    code: str
    original_url: str
    clicks: int
    created_at: datetime
