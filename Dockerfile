# Use an official Python runtime as a parent image
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Run as non-root user in production containers
RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

# Expose the port the app runs on (defaults to 8080 in Cloud Run)
EXPOSE 8080

# Define the command to run the application using Gunicorn
CMD ["gunicorn", "-c", "gunicorn_config.py", "app:app"]
