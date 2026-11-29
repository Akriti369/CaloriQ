FROM python:3.11-slim

WORKDIR /app

# System libraries required by OpenCV and Ultralytics
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

COPY backend/ ./backend/
COPY static/ ./static/
COPY templates/ ./templates/
COPY models/ ./models/
COPY caloriq_nutrition.csv .
COPY run.py .

RUN mkdir -p /app/uploads /tmp/Ultralytics && chmod -R 777 /app/uploads /tmp/Ultralytics

ENV HOST=0.0.0.0
ENV PORT=7860
ENV FLASK_DEBUG=0
ENV YOLO_CONFIG_DIR=/tmp/Ultralytics

EXPOSE 7860

# Single worker + 120s timeout prevents duplicate YOLO model RAM usage and cold-start timeouts
CMD ["sh", "-c", "gunicorn -w 1 -b 0.0.0.0:${PORT:-7860} --timeout 120 backend.app:app"]
