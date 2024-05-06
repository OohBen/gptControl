# FastAPI Cloud-Local Server

This project demonstrates how to create a cloud server that communicates with multiple local servers using FastAPI, WebSockets, and token-based authentication.

## Setup

### Cloud Server
1. Change the directory to the `cloud_server`.
2. Install dependencies: `pip install -r requirements.txt`
3. Start the server: `uvicorn main:app --host 0.0.0.0 --port 8080`

### Local Server
1. Navigate to the `local_server` directory.
2. Install dependencies: `pip install -r requirements.txt`
3. Start the server: `uvicorn main:app --host 0.0.0.0 --port 8000`

## Docker
To run the servers in Docker containers:
1. Navigate to the respective server directories (`cloud_server` or `local_server`).
2. Build the Docker image: `docker build -t <server_name> .`
3. Run the Docker container: `docker run -p <host_port>:<container_port> <server_name>`

Replace `<server_name>`, `<host_port>`, and `<container_port>` with appropriate values.
Updated line content for lines 3 and 4.
Updated line content for lines 3 and 4.
