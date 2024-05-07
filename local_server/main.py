import requests
import os
import time

CLOUD_API_URL = "https://gptcontrol.onrender.com"
HOME_DIR = r"C:\Users\bengo\OneDrive\Documents\gptControl"
POLLING_INTERVAL = 0.5  # seconds, you can adjust this

IGNORED_DIRS = {'.git', '.venv', '__pycache__', 'node_modules'}

def is_safe_path(base_path, target_path):
    base_path = os.path.realpath(base_path)
    target_path = os.path.realpath(target_path)
    return target_path.startswith(base_path)

def handle_command(request_id, command_data):
    command = command_data.get("command")
    if command == "list_files":
        sub_dir = command_data.get("directory", "") if None else ""
        directory = os.path.join(HOME_DIR, sub_dir)
        directory = os.path.realpath(directory)
        

        if not os.path.isdir(directory) or not is_safe_path(HOME_DIR, directory):
            result = {"message": "Invalid directory"}
        else:
            result = {"file_structure": get_file_structure(directory)}
    else:
        file_path = os.path.join(HOME_DIR, *command_data.get("file_path", "").split("/"))
        file_path = os.path.realpath(file_path)
        result = {"message": "Invalid command"}

        if not is_safe_path(HOME_DIR, file_path):
            result["message"] = "Unsafe path access denied"
        else:
            content = command_data.get("content")
            search_term = command_data.get("search_term")
            start_line = command_data.get("start_line")
            end_line = command_data.get("end_line")

            if command == "read":
                if os.path.exists(file_path):
                    with open(file_path, 'r') as f:
                        lines = f.readlines()
                    file_data = {i+1: line for i, line in enumerate(lines)}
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
                        lines = f.readlines()
                        updated_lines = []
                        
                        for i, line in enumerate(lines):
                            if start_line <= i + 1 <= end_line:
                                if command_data.get("replacement"):
                                    updated_lines.append(command_data["replacement"])
                                else:
                                    updated_lines.append(line)
                            else:
                                updated_lines.append(line)
                        
                        f.seek(0)
                        f.writelines(updated_lines)
                        f.truncate()
                    result["message"] = "File updated successfully"
                else:
                    result["message"] = "File not found"

    response = requests.post(f"{CLOUD_API_URL}/send_results", params={"request_id": request_id}, json={"result": result})
    if response.status_code != 200:
        print(f"Failed to send result: {response.status_code}, Response: {response.json()}")

def get_file_structure(start_path):
    file_structure = {}
    for dirpath, dirnames, filenames in os.walk(start_path):
        # Ignore specified directories
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]
        structure = {dirname: {} for dirname in dirnames}
        structure.update({filename: None for filename in filenames})
        file_structure[dirpath] = structure
    return file_structure

def poll_commands(token):
    while True:
        response = requests.get(f"{CLOUD_API_URL}/get_commands/{token}", timeout=10)
        if response.status_code == 200:
            commands = response.json()
            for request_id, command in commands.items():
                handle_command(request_id, command)
        time.sleep(POLLING_INTERVAL)

headers = {
    "Content-Type": "application/json",
    "User-Agent": "LocalServer/1.0",
    "Accept": "application/json"
}
response = requests.post(f"{CLOUD_API_URL}/issue_token", headers=headers)
if response.status_code == 200:
    token = response.json().get("token")
    print("Your token (give this to AI): ", token)
    poll_commands(token)
else:
    print("Failed to obtain a token from the cloud server. Response: ", response.json())
