FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libglib2.0-0 libsm6 libxext6 libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
COPY templates ./templates


EXPOSE 8000

CMD ["uvicorn", "veryfastapi:app", "--host", "127.0.0.1", "--port", "8000"]
