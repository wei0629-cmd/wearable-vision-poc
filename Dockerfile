FROM python:3.11-slim

ENV DEBIAN_FRONTEND=noninteractive

# Install system deps for OCR and common image handling
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tesseract-ocr \
        libglib2.0-0 \
        libsm6 \
        libxrender1 \
        libxext6 \
        wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app

RUN python -m pip install --upgrade pip
# Keep runtime deps minimal by default; users can include heavy weights locally
RUN pip install -r requirements.txt || true

CMD ["python", "-m", "src.main", "--image", "examples/sample_scene.jpg"]
