FROM python:3.14-slim

WORKDIR /app

COPY src/backend/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY src/backend/ .
COPY public/ ./public/

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8080

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
