import paho.mqtt.client as mqtt
import requests
import os
import json

broker_url = "bc9c4ae7fafc4a9db43bb6f8d783a602.s1.eu.hivemq.cloud"
broker_port = 8883

CLOUD_API_URL = "https://gptcontrol.onrender.com/issue_token"
HOME_DIR = r"C:\Users\bengo\OneDrive\Documents\gptControl"  # Change this to the safe home directory

def request_new_token():
    response = requests.post(CLOUD_API_URL)
    if response.status_code == 200:
        token = response.json().get("token")
        print(f"New token generated: {token}")
        return token
    else:
        print("Failed to obtain a token from the cloud server.")
        return None

def is_safe_path(base_path, target_path):
    # Ensure the target path is within the home directory
    return os.path.commonpath([base_path, target_path]) == base_path

def handle_command(command_data):
    command = command_data.get("command")
    file_path = command_data.get("file_path")
    if not is_safe_path(HOME_DIR, file_path):
        print("Attempted to access an unsafe path:", file_path)
        return "Unsafe path access denied"

    content = command_data.get("content")
    search_term = command_data.get("search_term")
    replacement = command_data.get("replacement")

    if command == "read":
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                return f.read()
        return "File not found"
    elif command == "write":
        with open(file_path, 'w') as f:
            f.write(content)
        return "File written successfully"
    elif command == "delete":
        if os.path.exists(file_path):
            os.remove(file_path)
            return "File deleted successfully"
        return "File not found"
    elif command == "update":
        if os.path.exists(file_path):
            with open(file_path, 'r+') as f:
                file_content = f.read()
                updated_content = file_content.replace(search_term, replacement)
                f.seek(0)
                f.write(updated_content)
                f.truncate()
            return "File updated successfully"
        return "File not found"
    return "Invalid command"

def on_message(client, userdata, message):
    command_data = json.loads(message.payload.decode())
    response = handle_command(command_data)
    print(response)

# Request a new token from the cloud server
token = request_new_token()

# Initialize MQTT client
mqtt_client = mqtt.Client()

# Set token for the connection
mqtt_client.username_pw_set(token)

# Enable TLS
mqtt_client.tls_set()

# Connect to the MQTT broker and subscribe to the topic
topic = token  # Use the token as the topic
mqtt_client.connect(broker_url, broker_port)
mqtt_client.subscribe(topic)
mqtt_client.on_message = on_message

# Start the loop to listen for messages
mqtt_client.loop_forever()
