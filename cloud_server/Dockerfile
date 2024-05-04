FROM python:3.9

WORKDIR /app
COPY . /app

RUN pip install -r requirements.txt

# Copy .env file to the Docker container
COPY .env .env

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
