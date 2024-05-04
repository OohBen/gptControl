FROM python:3.9

WORKDIR /app
COPY . /app

# Install dependencies
RUN pip install -r requirements.txt

# By default, Docker will automatically pass environment variables to the container if they are already present in the host machine's environment.

# Expose the application's port
EXPOSE 8080

# Run the FastAPI application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
