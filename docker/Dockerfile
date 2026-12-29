FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 

WORKDIR /app

COPY pyproject.toml ./
COPY src/ ./src/
COPY docker/ ./docker/

RUN pip install --no-cache-dir .
RUN pip install --no-cache-dir "pyarrow>=26.0.0"

# Create non-root user
RUN useradd --create-home appuser \
    && mkdir -p /data \
    && chown -R appuser:appuser /app /data

USER appuser

CMD ["python", "docker/run_preprocessing.py"]
