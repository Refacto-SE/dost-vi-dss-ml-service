# Stage 1: Install dependencies
FROM python:3.12.7-slim AS deps

# Set working directory inside container
WORKDIR /app

# Copy requirements first (for caching)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Stage 2: Build the app
FROM python:3.12.7-slim

# Set working directory
WORKDIR /app

# Copy installed dependencies from deps stage
COPY --from=deps /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=deps /usr/local/bin /usr/local/bin

# Copy source code (adjusted to your folder name)
COPY ./app ./app

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PORT=8000

# Expose port for the ML service
EXPOSE 8000

# Command to run the FastAPI app with Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
