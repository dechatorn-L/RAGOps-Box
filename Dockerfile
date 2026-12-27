FROM python:3.14-slim-trixie AS base
# poppler-utils provides pdftotext (ADR 0005)
RUN apt-get update \
    && apt-get install -y --no-install-recommends poppler-utils \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1

FROM base AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.8 /uv /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

# Same system packages as the runtime image, plus the test tools
FROM build AS test
RUN uv sync --locked
COPY . .
CMD ["pytest"]

FROM base AS runtime
COPY --from=build /app/.venv .venv
COPY app app
USER nobody
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
