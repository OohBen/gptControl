import requests
import time

CLOUD_API_URL = "https://gptcontrol.onrender.com"
HOME_DIR = "/path/to/home/directory"  # Change this to the safe home directory

def request_new_token():
    response = requests.post(f"{CLOUD_API_URL}/issue_token")
    if response.status_code == 200:
        token = response.json().get("token")
        print(f"[DEBUG] New token generated: {token}")
        return token
    else:
        print("[DEBUG] Failed to obtain a token from the cloud server.")
        return None

def is_safe_path(base_path, target_path):
    return os.path.commonpath([base_path, target_path]) == base_path

def handle_command(command_data):
    command = command_data.get("command")
    file_path = command_data.get("file_path")
    response = "Invalid command"

    if not is_safe_path(HOME_DIR, file_path):
        response = "Unsafe path access denied"
    else:
        content = command_data.get("content")
        search_term = command_data.get("search_term")
        replacement = command_data.get("replacement")
        print(f"[DEBUG] Handling command: {command}")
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

    print(f"[DEBUG] Command execution result: {response}")

def poll_commands(token):
    while True:
        response = requests.get(f"{CLOUD_API_URL}/get_commands/{token}")
        if response.status_code == 200:
            commands = response.json()
            for command in commands:
                handle_command(command)
        else:
            print(f"[DEBUG] Failed to fetch commands: {response.status_code}")
        
        time.sleep(1)  # Short polling interval of 1 second

# Get a new token and start polling for commands
token = request_new_token()
if token:
    poll_commands(token)
