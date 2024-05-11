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
    file_path = os.path.join(HOME_DIR, *(command_data.get("file_path") or "").split("/"))
    file_path = os.path.realpath(file_path)
    relative_path = os.path.relpath(file_path, HOME_DIR)  # Get relative path

    if command == "list_files":
        if not os.path.isdir(file_path) or not is_safe_path(HOME_DIR, file_path):
            result = {"message": f"Invalid directory: {relative_path} 🚫"}
            print(f"Attempted to list files in an invalid directory: {relative_path} 🚫")
        else:
            result = {"file_structure": get_file_structure(file_path)}
            print(f"Directory structure retrieved successfully for: {relative_path} 📂")
    elif command == "read":
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:  # Specify encoding here
                lines = f.readlines()
            file_data = {i+1: line.strip() for i, line in enumerate(lines)}
            result = {"file_data": file_data}
            print(f"File read successfully: {relative_path} 📖")
        else:
            result = {"message": f"File not found: {relative_path} 🔍"}
            print(f"File not found for reading: {relative_path} 🔍")
    elif command == "write":
        with open(file_path, 'w', encoding='utf-8') as f:  # Specify encoding here
            f.write(command_data.get("content", ""))
        result = {"message": f"File written successfully: {relative_path} ✍️"}
        print(f"File written successfully: {relative_path} ✍️")
    elif command == "delete":
        if os.path.exists(file_path):
            os.remove(file_path)
            result = {"message": f"File deleted successfully: {relative_path} 🗑️"}
            print(f"File deleted successfully: {relative_path} 🗑️")
        else:
            result = {"message": f"File not found: {relative_path} 🔍"}
            print(f"File not found for deletion: {relative_path} 🔍")
    elif command == "update":
        if os.path.exists(file_path):
            start_line = command_data.get("start_line")
            end_line = command_data.get("end_line")
            content = command_data.get("content")
            with open(file_path, 'r+', encoding='utf-8') as f:  # Specify encoding here
                lines = f.readlines()
                # Split the new content into a list of lines
                new_content_lines = content.split('\n')

                # Prepare the new lines to be written by slicing and appending
                new_lines = lines[:start_line-1] + new_content_lines

                # Calculate the number of lines actually needed to be replaced
                num_lines_to_replace = end_line - start_line + 1
                remaining_lines = num_lines_to_replace - len(new_content_lines)

                # If new content is less than the range, skip the excess lines
                if remaining_lines > 0:
                    new_lines += lines[end_line:]
                else:
                    # If new content exceeds the range, add remaining lines right after
                    new_lines += lines[start_line - 1 + len(new_content_lines):]

                # Write the new lines back to the file, ensuring not to double-add new lines
                f.seek(0)
                for line in new_lines:
                    if line.endswith('\n'):
                        f.write(line)
                    else:
                        f.write(line + '\n')
                f.truncate()

            result = {"message": f"File updated successfully: {relative_path}"}
            print(f"File updated successfully: {relative_path} 🔧")
        else:
            result = {"message": f"File not found: {relative_path}"}
            print(f"File not found for update: {relative_path} 🔍")
    else:
        result = {"message": f"Invalid command: {command} 🚫"}
        print(f"Invalid command attempted: {command} on {relative_path} 🚫")

    response = requests.post(f"{CLOUD_API_URL}/send_results", params={"request_id": request_id}, json={"result": result})
    if response.status_code != 200:
        print(f"Failed to send result: {response.status_code}, Response: {response.json()}")

def get_file_structure(start_path):
    file_structure = {}
    for dirpath, dirnames, filenames in os.walk(start_path):
        rel_dirpath = os.path.relpath(dirpath, HOME_DIR)  # Convert to relative path
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]
        structure = {dirname: {} for dirname in dirnames}
        structure.update({filename: None for filename in filenames})
        file_structure[rel_dirpath] = structure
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
    print(f"Token obtained (give this to the AI): {token}")
    poll_commands(token)
else:
    print(f"Failed to obtain a token from the cloud server. Response: {response.json()}")
