FROM python:3.14-slim-trixie AS base
# poppler-utils provides pdftotext (ADR 0005)
RUN apt-get update \
    && apt-get install -y --no-install-recommends poppler-utils \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
# multilingual-e5-small in int8, pinned by commit and hash. It is part of the image, so
# starting the stack downloads nothing. 755, because the mode also goes to the new folders
ARG E5=https://huggingface.co/intfloat/multilingual-e5-small/resolve/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx
ADD --chmod=755 --checksum=sha256:dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88 \
    $E5/model_qint8_avx512_vnni.onnx models/multilingual-e5-small/model.onnx
ADD --chmod=755 --checksum=sha256:0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39 \
    $E5/tokenizer.json models/multilingual-e5-small/tokenizer.json
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
# ONNX Runtime reports to Microsoft by default
ENV ORT_DISABLE_TELEMETRY=1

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
COPY corpus corpus
COPY app app
USER nobody
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
