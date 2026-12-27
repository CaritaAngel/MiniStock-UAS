# Tahap 1: Menginstal dependency
FROM python:3.13-slim AS builder

WORKDIR /build

COPY requirements.txt .

RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# Tahap 2: Menyiapkan image aplikasi
FROM python:3.13-slim

LABEL org.opencontainers.image.version="1.1"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5001

WORKDIR /app

COPY --from=builder /install /usr/local

COPY app.py .

# Menjalankan aplikasi tanpa akses root
USER 10001:10001

EXPOSE 5001

CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT} --workers 2 --access-logfile - app:app"]
