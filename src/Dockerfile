# ==========================================
# Stage 1: Builder (Dependencies compile karega)
# ==========================================
FROM python:3.11-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ==========================================
# Stage 2: Runtime (Clean, Patched & Non-Root)
# ==========================================
FROM python:3.11-slim AS runtime

# 1. OS security patches apply karein (fixes libzstd1 CVE)
# 2. Unused build tools (setuptools, wheel) remove karein (fixes jaraco.context & wheel CVEs)
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/* \
    && pip uninstall -y setuptools wheel \
    && groupadd -r appgroup && useradd -r -g appgroup -u 10001 appuser

WORKDIR /app

COPY --from=builder /install /usr/local
COPY app/ ./app/

RUN chown -R appuser:appgroup /app

USER 10001

ENV PYTHONPATH=/app
ENV HOST=0.0.0.0
EXPOSE 5000

CMD ["python", "app/main.py"]
