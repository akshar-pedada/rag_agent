# ---------------------------------------------------------
# Stage 1 — Builder (install dependencies here)
# ---------------------------------------------------------
FROM python:3.11-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv

WORKDIR /app

# Install uv
RUN pip install uv

# Copy dependency metadata only (for caching)
COPY requirements.txt .

# Create virtual environment using uv
RUN uv venv /opt/venv && \
    uv pip install -r requirements.txt --compile-bytecode


# ---------------------------------------------------------
# Stage 2 — Runtime (minimal, clean)
# ---------------------------------------------------------
FROM python:3.11-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copy venv from builder stage
COPY --from=builder /opt/venv /opt/venv

# Use venv automatically
ENV PATH="/opt/venv/bin:$PATH"

# Copy your project source
COPY . /app

EXPOSE 8080

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
