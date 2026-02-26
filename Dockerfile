FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000 \
    MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2

WORKDIR /app

# Install dependencies 
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src ./src

EXPOSE 5000

# Production server
CMD ["python", "-m", "waitress", "--host=0.0.0.0", "--port=5000", "src.app:app"]
