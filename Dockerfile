# syntax=docker/dockerfile:1
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=5000

WORKDIR /app

# Installer les dépendances avant de copier tout le code pour profiter du cache Docker
COPY requirements.txt ./
RUN pip install --upgrade pip setuptools wheel \
    && pip install -r requirements.txt

# Copier le code de l'application
COPY . .

# Exclure les fichiers sensibles via .dockerignore plutôt que dans l'image

RUN adduser --disabled-password --gecos '' appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 5000

CMD ["uvicorn", "main_fastapi:app", "--host", "0.0.0.0", "--port", "5000"]
