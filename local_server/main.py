import requests
import os
import base64
import time

CLOUD_API_URL = "https://gptcontrol.onrender.com"
HOME_DIR = r"C:\Users\bengo\OneDrive\Documents\gptControl"

def is_safe_path(base_path, target_path):
    return os.path.commonpath([base_path, target_path]) == base_path

def handle_command(command_data):
    command = command_data.get("command")
    file_path = os.path.join(HOME_DIR, command_data.get("file_path"))
    result = {"message": "Invalid command"}

    if not is_safe_path(HOME_DIR, file_path):
        result["message"] = "Unsafe path access denied"
    else:
        content = command_data.get("content")
        search_term = command_data.get("search_term")
        replacement = command_data.get("replacement")
        print(f"[DEBUG] Handling command: {command}")
        if command == "read":
            if os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    file_data = f.read()
                result = {"file_data": base64.b64encode(file_data).decode('utf-8')}
            else:
                result["message"] = "File not found"
        elif command == "write":
            with open(file_path, 'w') as f:
                f.write(content)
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

    print(f"[DEBUG] Command execution result: {result}")
    return result

def poll_commands(token):
    while True:
        response = requests.get(f"{CLOUD_API_URL}/get_commands/{token}")
        if response.status_code == 200:
            commands = response.json()
            print(f"[DEBUG] Commands received: {commands}")  # Debugging received commands
            for command in commands:
                result = handle_command(command)
                requests.post(f"{CLOUD_API_URL}/send_results", json={"token": token, "result": result})
        else:
            print(f"[DEBUG] Failed to fetch commands for token {token}: {response.status_code}, Response: {response.json()}")
        
        time.sleep(1)


response = requests.post(f"{CLOUD_API_URL}/issue_token", headers={"Content-Type": "application/json"})
if response.status_code == 200:
    token = response.json().get("token")
    print(f"[DEBUG] Received token: {token}")
    poll_commands(token)
else:
    print("[DEBUG] Failed to obtain a token from the cloud server.")
