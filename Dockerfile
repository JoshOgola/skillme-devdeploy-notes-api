# Stage 1: Build and install dependencies
FROM python:3.14-slim AS builder

WORKDIR /build

COPY requirements.txt .

RUN pip install --no-cache-dir --prefix=/install -r requirements.txt


# Stage 2: Create the final runtime image
FROM python:3.14-slim AS runtime

WORKDIR /app

# Copy installed dependencies from the builder
COPY --from=builder /install /usr/local

# Copy application files
COPY app.py .
COPY wsgi.py .

# Run as a non-root user
RUN useradd --create-home --shell /usr/sbin/nologin appuser \
    && chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "wsgi:app"]
