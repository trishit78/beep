# Fresher job feed API: GET /jobs?city=Pune&q=analyst
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install dependencies first so this layer is cached when only code changes
COPY requirements.txt .
RUN pip install -r requirements.txt uvicorn==0.56.0

COPY jobfeed/ jobfeed/
COPY api/ api/
COPY data/ data/

# Run as a non-root user
RUN useradd --create-home --uid 1000 app
USER app

EXPOSE 8000
# PORT can be overridden by the hosting platform
CMD ["sh", "-c", "exec uvicorn api.index:app --host 0.0.0.0 --port ${PORT:-8000}"]
