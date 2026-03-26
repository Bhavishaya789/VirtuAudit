FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source — .env is excluded via .dockerignore (secrets stay out of image)
COPY . .

# HF Spaces standard port
EXPOSE 7860

# OPENAI_API_KEY and MONGO_URI are injected at runtime via HF Space secrets
# or docker run -e OPENAI_API_KEY=... -e MONGO_URI=...
ENV OPENENV_BASE_URL=http://localhost:7860

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]
