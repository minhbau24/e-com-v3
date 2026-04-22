FROM python:3.10-slim

WORKDIR /app

# Install system dependencies required for mysqlclient
RUN apt-get update && apt-get install -y \
    pkg-config \
    default-libmysqlclient-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies with CPU-only PyTorch
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt \
    --extra-index-url https://download.pytorch.org/whl/cpu

# Copy application code
COPY . .

# Expose port
EXPOSE 8004

# Run the service
CMD ["gunicorn", "--bind", "0.0.0.0:8004", "--workers", "2", "--timeout", "120", "app.wsgi:application"]
