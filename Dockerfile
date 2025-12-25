# Use a slim Python image
FROM python:3.10-slim

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Increase timeout for slow connections
ENV UV_HTTP_TIMEOUT=3000

# Install dependecies using uv
RUN uv sync 

# Copy the rest of the application code
COPY . .

# Expose the FastAPI port
EXPOSE 8000

# Set PYTHONPATH to root
ENV PYTHONPATH=/app

# Run the FastAPI server
CMD ["uv", "run", "python", "API/endpoints.py"]
