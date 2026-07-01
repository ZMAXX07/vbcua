# Use official Python 3.10 runtime as base image
FROM python:3.10-slim

# Prevent Python from writing pyc files to disk and buffering stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory in container
WORKDIR /app

# Install system dependencies (build-essential for bcrypt, ffmpeg for Whisper, libsndfile1 for Librosa)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ffmpeg \
    libsndfile1 \
    git \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Copy only the requirements list first to leverage Docker cache
COPY requirements.txt /app/

# Install python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Pre-download NLTK datasets to prevent runtime network delays/failures during startup
RUN python -m nltk.downloader vader_lexicon punkt

# Copy the entire workspace into the container
COPY . /app/

# Create staging directories for uploads and reports inside container
RUN mkdir -p /app/uploads /app/reports /app/database

# Expose ports: 8000 (FastAPI Backend) and 8501 (Streamlit Frontend)
EXPOSE 8000
EXPOSE 8501

# Default command can be overridden by docker-compose, binds dynamically to Render's PORT environment variable
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
