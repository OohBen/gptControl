import requests
import os
import time

CLOUD_API_URL = "https://gptcontrol.onrender.com"
HOME_DIR = r"C:\Users\bengo\OneDrive\Documents\gptControl"
POLLING_INTERVAL = 5  # seconds, you can adjust this

def is_safe_path(base_path, target_path):
    return os.path.commonpath([base_path, target_path]) == base_path

def handle_command(request_id, command_data):
    command = command_data.get("command")
    file_path = os.path.join(HOME_DIR, command_data.get("file_path"))
    result = {"message": "Invalid command"}

    if not is_safe_path(HOME_DIR, file_path):
        result["message"] = "Unsafe path access denied"
    else:
        content = command_data.get("content")
        search_term = command_data.get("search_term")
        replacement = command_data.get("replacement")
        if command == "read":
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    file_data = f.read()
                result = {"file_data": file_data}
            else:
                result["message"] = "File not found"
        elif command == "write":
            with open(file_path, 'w') as f:
                f.write(content or "")
            result["message"] = "File written successfully"
        elif command == "delete":
            if os.path.exists(file_path):
                os.remove(file_path)
                result["message"] = "File deleted successfully"
            else:
                result["message"] = "File not found"
        elif command == "update":
            if os.path.exists(file_path):
                with open(file_path, 'r+') as f:
                    file_content = f.read()
                    updated_content = file_content.replace(search_term, replacement)
                    f.seek(0)
                    f.write(updated_content)
                    f.truncate()
                result["message"] = "File updated successfully"
            else:
                result["message"] = "File not found"

    response = requests.post(f"{CLOUD_API_URL}/send_results", params={"request_id": request_id}, json={"result": result})
    if response.status_code != 200:
        print(f"[DEBUG] Failed to send result: {response.status_code}, Response: {response.json()}")

def poll_commands(token):
    while True:
        response = requests.get(f"{CLOUD_API_URL}/get_commands/{token}", timeout=10)
        if response.status_code == 200:
            commands = response.json()
            for request_id, command in commands.items():
                handle_command(request_id, command)
        time.sleep(POLLING_INTERVAL)  # Adjust polling interval

response = requests.post(f"{CLOUD_API_URL}/issue_token", headers={"Content-Type": "application/json"})
if response.status_code == 200:
    token = response.json().get("token")
    poll_commands(token)
