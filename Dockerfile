# Dockerfile

# Stage 1: Build Stage
# Use a lean official Python image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file and install dependencies
# This is done before copying the rest of the code for Docker caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose the port Uvicorn will listen on
EXPOSE 8000

# Command to run the application using Uvicorn
# The command must use 0.0.0.0 for the host so it's accessible externally
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]