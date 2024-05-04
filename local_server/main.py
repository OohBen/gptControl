from fastapi import FastAPI, WebSocket
import os
import requests
import json

app = FastAPI()

CLOUD_API_URL = "http://cloud_server_url:8080/issue_token"  # Replace with the actual cloud server URL
SERVER_URL = "ws://cloud_server_url:8080/ws"  # Replace with the actual cloud server WebSocket URL

def request_new_token():
    response = requests.post(CLOUD_API_URL)
    if response.status_code == 200:
        return response.json().get("token")
    else:
        print("Failed to obtain a token from the cloud server.")
        return None

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    token = request_new_token()
    if not token:
        return

    await websocket.accept(headers={"Authorization": token})
    while True:
        message = await websocket.receive_text()
        data = json.loads(message)
        command = data.get("command")
        file_path = data.get("file_path")
        content = data.get("content")
        search_term = data.get("search_term")
        replacement = data.get("replacement")

        response = "Invalid command"

        if command == "read":
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    response = f.read()
            else:
                response = "File not found"
        elif command == "write":
            with open(file_path, 'w') as f:
                f.write(content)
            response = "File written successfully"
        elif command == "delete":
            if os.path.exists(file_path):
                os.remove(file_path)
                response = "File deleted successfully"
            else:
                response = "File not found"
        elif command == "update":
            if os.path.exists(file_path):
                with open(file_path, 'r+') as f:
                    file_content = f.read()
                    updated_content = file_content.replace(search_term, replacement)
                    f.seek(0)
                    f.write(updated_content)
                    f.truncate()
                response = "File updated successfully"
            else:
                response = "File not found"

        await websocket.send_text(response)
