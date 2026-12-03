# 1. Image de base : Debian minimale avec Python 3.12
FROM python:3.12-slim

# 2. Réglages Python adaptés aux conteneurs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# 3. Dossier de travail dans le conteneur
WORKDIR /app

# 4. D'abord les dépendances (elles changent rarement : couche mise en cache)
COPY requirements.txt .
RUN pip install -r requirements.txt

# 5. Ensuite le code (il change souvent)
COPY app/ ./app/

# 6. Sécurité : on ne tourne pas en root
RUN useradd --create-home --uid 1000 appuser
USER appuser

# 7. Documentation : l'app écoute sur le port 8000
EXPOSE 8000

# 8. Docker vérifie régulièrement que l'app répond sur /health
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)" || exit 1

# 9. Commande de démarrage
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]