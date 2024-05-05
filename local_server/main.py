import paho.mqtt.client as mqtt
import requests
import os
import json

broker_url = "bc9c4ae7fafc4a9db43bb6f8d783a602.s1.eu.hivemq.cloud"
broker_port = 8883

CLOUD_API_URL = "https://gptcontrol.onrender.com/issue_token"
HOME_DIR = "/path/to/home/directory"  # Change this to the safe home directory

def request_new_token():
    response = requests.post(CLOUD_API_URL)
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
    response_topic = command_data.get("response_topic")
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

    print(f"[DEBUG] Publishing response to {response_topic}: {response}")
    mqtt_client.publish(response_topic, response)

def on_message(client, userdata, message):
    command_data = json.loads(message.payload.decode())
    print(f"[DEBUG] Received command on topic {message.topic}: {command_data}")
    handle_command(command_data)

token = request_new_token()

mqtt_client = mqtt.Client()
mqtt_client.username_pw_set(token)
mqtt_client.tls_set()

topic = token
mqtt_client.connect(broker_url, broker_port)
mqtt_client.subscribe(topic)
mqtt_client.on_message = on_message

print(f"[DEBUG] Subscribed to topic: {topic}")

mqtt_client.loop_forever()
