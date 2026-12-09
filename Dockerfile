FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PUBLIC_DEMO_ONLY=1
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY web.py ./
EXPOSE 8000
CMD ["sh", "-c", "uvicorn web:app --host 0.0.0.0 --port ${PORT:-8000}"]
