FROM python:3.12-slim-bookworm

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends curl git tini && \
    rm -rf /var/lib/apt/lists/*

# Copier d'abord pyproject.toml et installer les deps
COPY pyproject.toml .
RUN pip install --no-cache-dir httpx pytest 2>&1 | tail -3

# Copier le code source
COPY src/ ./src/
COPY tests/ ./tests/

ENV PYTHONPATH=/app/src:/app

CMD ["python", "-m", "python_lsp_test.cli"]
