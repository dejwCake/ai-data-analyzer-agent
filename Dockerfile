# -----------------------------
# Stage 1: Build environment
# -----------------------------
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Prevent Python from writing .pyc files
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy your project files (adjust paths if needed)
COPY . /app

# Install essentials
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc curl git && \
    rm -rf /var/lib/apt/lists/*

# -----------------------------
# Stage 2: Install dependencies
# -----------------------------
# Install Python dependencies
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# -----------------------------
# Stage 3: Runtime setup
# -----------------------------
# Copy .env so the container can read it at runtime
COPY .env /app/.env

# Load .env automatically
ENV DOTENV_PATH=/app/.env

# -----------------------------
# Stage 4: Default command
# -----------------------------
# Expose port if E2B or your server might need it
EXPOSE 8000

# Start your main agent entrypoint (adjust if main entry changes)
CMD ["python", "main.py"]