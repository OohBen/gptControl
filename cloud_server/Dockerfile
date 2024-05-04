FROM python:3.9

WORKDIR /app
COPY . /app

# Install dependencies
RUN pip install -r requirements.txt

# Set environment variables directly in the Dockerfile
ENV DB_HOST=dpg-corc5n7sc6pc73dmh03g-a.oregon-postgres.render.com
ENV DB_PORT=5432
ENV DB_NAME=tokens_ow4a
ENV DB_USER=tokens_ow4a_user
ENV DB_PASSWORD=GoFtYY3Ev2ZniSw8oqFTBYkFwXjqo7Ma

# Expose the application's port
EXPOSE 8080

# Run the FastAPI application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
