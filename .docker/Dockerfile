FROM python:3.11-slim

WORKDIR /app

# Avoid .pyc and enable unbuffered output
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Use base image defaults; no extra OS packages unless requirements need them
# (If a future dependency needs system libs, add only the minimal libs here.)

# Install Python dependencies first for better layer caching
COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . /app

CMD ["python", "main.py"]
