# syntax=docker/dockerfile:1.7

FROM node:22-bookworm-slim AS web-build
WORKDIR /src
COPY . /src
RUN set -eux; \
    mkdir -p /out/static; \
    if [ -f /src/web/package.json ]; then \
      cd /src/web; \
      if [ -f package-lock.json ]; then npm ci --no-audit --no-fund; else npm install --no-audit --no-fund; fi; \
      npm run build; \
      index_file="$(find /src/web/dist -name index.html | head -n 1 || true)"; \
      if [ -n "$index_file" ]; then \
        dist_dir="$(dirname "$index_file")"; \
        cp -R "$dist_dir"/. /out/static/; \
      fi; \
    fi

FROM python:3.13-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000 \
    STATIC_ASSETS_DIR=/app/static \
    APP_ENV=production

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates curl && \
    rm -rf /var/lib/apt/lists/*

COPY --from=web-build /out/static /app/static
COPY . /src

RUN set -eux; \
    if [ -f /src/api/pyproject.toml ]; then \
      pip install /src/api; \
    elif [ -f /src/api/requirements.txt ]; then \
      pip install -r /src/api/requirements.txt; \
    fi; \
    rm -rf /src

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
