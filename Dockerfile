# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set environment variables to prevent Python from writing pyc files to disc
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Build arguments for API credentials
ARG API_ID
ARG API_HASH

# Set environment variables from build arguments
ENV API_ID=${API_ID}
ENV API_HASH=${API_HASH}

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container at /app
COPY requirements.txt /app/

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application's code into the container at /app
COPY . /app/

# Install system dependencies for potential native packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Compile Babel translations
RUN cd /app/bot && python -m babel compile -d locales -D messages

# Create a startup script
RUN echo '#!/bin/bash\n\
echo "Starting Downloader..."\n\
echo "Compiling translations..."\n\
cd /app/bot && python -m babel compile -d locales -D messages\n\
echo "Running database migrations..."\n\
cd /app/bot && alembic upgrade head\n\
echo "Migrations completed. Starting bot..."\n\
python /app/bot/main.py' > /app/start.sh && chmod +x /app/start.sh

RUN echo '#!/bin/bash\n\
echo "Starting Worker..."\n\
python /app/bot/rq_worker.py' > /app/rq.sh && chmod +x /app/rq.sh

# Command to run the application
CMD ["/app/start.sh"]
