# Only needed if you deploy to Hugging Face Spaces (Docker SDK) or Render's
# Docker runtime. The native Python runtime on Render ignores this file.
FROM python:3.11-slim

WORKDIR /app

# Copy requirements first so Docker caches the dependency layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Hugging Face Spaces routes traffic to port 7860 by default.
ENV PORT=7860
EXPOSE 7860

CMD ["sh", "-c", "gunicorn application:application --bind 0.0.0.0:${PORT} --workers 1 --threads 4 --timeout 120"]
