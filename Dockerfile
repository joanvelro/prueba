FROM python:3.12.11-slim

RUN apt-get update && apt-get install -y git curl build-essential \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin:$PATH"

WORKDIR /app

COPY pyproject.toml uv.lock* ./

RUN uv venv .venv && uv sync

ENV PATH="/app/.venv/bin:$PATH"

COPY . .

ENV PYTHONPATH=/app/src

CMD ["bash"]
