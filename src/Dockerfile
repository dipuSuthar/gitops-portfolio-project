# ==========================================
# Stage 1: Builder (Dependencies compile and install)
# ==========================================
FROM python:3.11-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ==========================================
# Stage 2: Runtime (Clean, Small & Non-Root)
# ==========================================
FROM python:3.11-slim AS runtime


RUN groupadd -r appgroup && useradd -r -g appgroup -u 10001 appuser

WORKDIR /app


COPY --from=builder /install /usr/local
COPY app/ ./app/

RUN chown -R appuser:appgroup /app

USER 10001

EXPOSE 5000

CMD ["python", "app/main.py"]