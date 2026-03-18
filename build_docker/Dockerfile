# syntax=docker/dockerfile:1.7-labs

# ---------------------------------------------------------
# Stage 1: Builder
# ---------------------------------------------------------
FROM python:3.11-slim AS builder

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PATH="/root/.local/bin:/usr/local/bin:${PATH}"

#    UV_SYSTEM_PYTHON=1 \
# UV_PROJECT_ENVIRONMENT="/usr/local" \
# Dependencias del sistema
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl build-essential python3-venv ca-certificates \
    && update-ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Instalar uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh

WORKDIR /app

# Copiar solo metadata para maximizar la caché
COPY pyproject.toml uv.lock* ./
COPY README.md ./
COPY src/ ./src/
COPY interface ./interface


RUN echo "Contenido de /app:" && ls -la /app \
 && echo "Contenido de /app/interface:" && ls -la /app/interface || true


# Instalar dependencias (con caché de BuildKit)
#RUN --mount=type=cache,target=/root/.cache/pip \
#    --mount=type=cache,target=/root/.cache/uv \
#    uv sync --frozen --no-dev
RUN uv venv .venv && uv sync
#RUN uv sync --frozen --no-dev


COPY entrypoint_build_docker.sh /app/entrypoint_build_docker.sh
RUN chmod +x /app/entrypoint_build_docker.sh


# ---------------------------------------------------------
# Stage 2: Runtime environment
# ---------------------------------------------------------
FROM python:3.11-slim


ENV PYTHONUNBUFFERED=1 \
    PYTHONPATH="/app/src" \
    PATH="/app/.venv/bin:${PATH}"


# Dependencias mínimas del sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libxext6 \
    libxrender1 \
    libsm6 \
    libgl1 \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*




WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /usr/local /usr/local
COPY --from=builder /app/src ./src
COPY --from=builder /app/interface ./interface
COPY --from=builder /app/entrypoint_build_docker.sh ./entrypoint_build_docker.sh

#VOLUME ["/data/"]
VOLUME ["/app/data"]

ENTRYPOINT ["./entrypoint_build_docker.sh"]

#CMD ["python", "-m", "src.cobas.routing.main"]
