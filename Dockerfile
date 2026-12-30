FROM ghcr.io/astral-sh/uv:0.13.9-python3.12-trixie-slim

WORKDIR /app

# Paketler koddan önce kurulur: kod değişince bu adım önbellekten gelir.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache --compile-bytecode

COPY backend/app ./app

# Uygulama tam yetkili root kullanıcısıyla çalışmaz.
RUN useradd --system --no-create-home appuser
USER appuser

ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000

# 0.0.0.0: container dışından gelen istekleri de kabul eder.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
