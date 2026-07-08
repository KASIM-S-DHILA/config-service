FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py .
COPY config.development.yaml .
COPY .env .

# Layer 4: OS-level environment variables (APP_* prefix), assigned values.
ENV APP_WORKERS=1
ENV APP_LOG_LEVEL=warning

EXPOSE 8080

CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}
