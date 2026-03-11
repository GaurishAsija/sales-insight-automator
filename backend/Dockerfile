# Container image for the FastAPI backend service.
FROM python:3.11

WORKDIR /app

# Keep Python logs unbuffered and avoid writing `.pyc` files inside the container.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
# Install Python dependencies before copying the app for better layer caching.
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY app ./app

# FastAPI listens on port 8000 inside the container.
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
